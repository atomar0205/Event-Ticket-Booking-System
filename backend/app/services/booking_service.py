from decimal import Decimal
from typing import Optional
from sqlalchemy import func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from ..exceptions import ForbiddenError, NotFoundError, ValidationError
from ..models import Booking, Event, GroupPlan, GroupPlanMember, SeatReservation, User, ensure_utc, utc_now


def list_available_seats(
    db: Session,
    *,
    event_id: int,
    include_all_open_seats: bool = False,
) -> list[int]:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Event not found")

    active_tickets = (
        db.query(func.coalesce(func.sum(Booking.tickets), 0))
        .filter(Booking.event_id == event_id, Booking.status == "confirmed")
        .scalar()
    )
    occupied = {
        reservation.seat_number
        for reservation in db.query(SeatReservation)
        .filter(SeatReservation.event_id == event_id)
        .all()
    }
    capacity = max(event.seats_available + int(active_tickets), max(occupied, default=0))
    available = [number for number in range(1, capacity + 1) if number not in occupied]
    while len(available) < event.seats_available:
        capacity += 1
        available.append(capacity)
    return available if include_all_open_seats else available[:event.seats_available]


def book_tickets(
    db: Session,
    *,
    event_id: int,
    user: User,
    tickets: int,
    seat_numbers: Optional[list[int]] = None,
    group_code: Optional[str] = None,
) -> Booking:
    if tickets < 1:
        raise ValidationError("Number of tickets must be a whole number of at least 1")

    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Event not found")

    if ensure_utc(event.date_time) <= utc_now():
        raise ValidationError("Cannot book tickets for an event that has already started or passed")

    group_plan_id = None
    if group_code:
        group_plan = db.query(GroupPlan).filter(GroupPlan.invite_code == group_code).first()
        if not group_plan or group_plan.event_id != event_id:
            raise NotFoundError("Group plan not found for this event")
        is_member = db.query(GroupPlanMember).filter(
            GroupPlanMember.group_plan_id == group_plan.id,
            GroupPlanMember.user_id == user.id,
        ).first()
        if not is_member:
            raise ForbiddenError("Join the group plan before booking with its invite link")
        group_plan_id = group_plan.id

    if seat_numbers is not None and len(seat_numbers) != tickets:
        raise ValidationError("Select exactly one seat for each ticket")

    event_primary_key = event.id
    unit_price = Decimal(str(event.ticket_price))

    # Release the read transaction before upgrading to a write transaction.
    # SQLite can otherwise reject one of two concurrent read-to-write upgrades
    # with SQLITE_BUSY even when seats remain available.
    db.rollback()

    # Atomic conditional update prevents overselling under concurrent requests.
    result = db.execute(
        update(Event)
        .where(Event.id == event_primary_key, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount == 0:
        db.rollback()
        latest = db.query(Event).filter(Event.id == event_id).first()
        available = latest.seats_available if latest else 0
        raise ValidationError(f"Only {available} seat(s) available for this event")

    total_price = (unit_price * tickets).quantize(Decimal("0.01"))

    booking = Booking(
        user_id=user.id,
        event_id=event_primary_key,
        tickets=tickets,
        total_price=total_price,
        status="confirmed",
        group_plan_id=group_plan_id,
    )
    db.add(booking)
    db.flush()

    # Choose automatic seats only after the atomic inventory update serializes
    # concurrent bookings. User-selected seats are checked again under that lock.
    available = list_available_seats(
        db,
        event_id=event_primary_key,
        include_all_open_seats=True,
    )
    if len(available) < tickets:
        db.rollback()
        raise ValidationError(f"Only {len(available)} seat(s) available for this event")
    if seat_numbers is None:
        seat_numbers = available[:tickets]
    elif any(seat not in available for seat in seat_numbers):
        db.rollback()
        raise ValidationError("One or more selected seats are no longer available. Refresh and choose again.")

    db.add_all(
        SeatReservation(event_id=event_primary_key, booking_id=booking.id, seat_number=seat_number)
        for seat_number in seat_numbers
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValidationError("One or more selected seats were just booked. Refresh and choose again.")

    return (
        db.query(Booking)
        .options(joinedload(Booking.event))
        .filter(Booking.id == booking.id)
        .first()
    )


def add_seats(db: Session, *, event_id: int, seats: int) -> Event:
    if seats < 1:
        raise ValidationError("Seats to add must be a whole number of at least 1")

    result = db.execute(
        update(Event)
        .where(Event.id == event_id)
        .values(seats_available=Event.seats_available + seats)
    )
    if result.rowcount == 0:
        db.rollback()
        raise NotFoundError("Event not found")

    db.commit()
    return db.query(Event).filter(Event.id == event_id).first()


def list_user_bookings(db: Session, *, user_id: int) -> list[Booking]:
    return (
        db.query(Booking)
        .options(joinedload(Booking.event))
        .filter(Booking.user_id == user_id)
        .order_by(Booking.booked_at.desc(), Booking.id.desc())
        .all()
    )


def cancel_booking(db: Session, *, booking_id: int, user: User) -> Booking:
    booking = (
        db.query(Booking)
        .options(joinedload(Booking.event))
        .filter(Booking.id == booking_id)
        .first()
    )
    if not booking:
        raise NotFoundError("Booking not found")

    if booking.user_id != user.id:
        raise ForbiddenError("You can only cancel your own bookings")

    if booking.status == "cancelled":
        raise ValidationError("This booking has already been cancelled")

    if ensure_utc(booking.event.date_time) <= utc_now():
        raise ValidationError("Cannot cancel a booking after the event has started")

    # Conditional update guarantees concurrent cancel calls cannot double-restore seats.
    updated = db.execute(
        update(Booking)
        .where(Booking.id == booking_id, Booking.status == "confirmed")
        .values(status="cancelled")
    )
    if updated.rowcount == 0:
        db.rollback()
        raise ValidationError("This booking has already been cancelled")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.query(SeatReservation).filter(SeatReservation.booking_id == booking_id).delete()
    db.commit()
    db.expire_all()

    return (
        db.query(Booking)
        .options(joinedload(Booking.event))
        .filter(Booking.id == booking_id)
        .first()
    )
