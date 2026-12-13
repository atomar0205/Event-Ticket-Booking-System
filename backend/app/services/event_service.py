from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..exceptions import ConflictError, NotFoundError, ValidationError
from ..models import Booking, Event, ensure_utc, utc_now
from ..schemas import EventCreate, EventUpdate


def list_upcoming_events(db: Session) -> list[Event]:
    now = utc_now()
    return (
        db.query(Event)
        .filter(Event.date_time > now)
        .order_by(Event.date_time.asc())
        .all()
    )


def search_events(
    db: Session,
    *,
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
) -> list[Event]:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise ValidationError("min_price cannot be greater than max_price")
    if start_date and end_date and ensure_utc(start_date) > ensure_utc(end_date):
        raise ValidationError("start_date cannot be later than end_date")

    query = db.query(Event)

    if name:
        query = query.filter(Event.name.ilike(f"%{name.strip()}%"))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue.strip()}%"))
    if category:
        query = query.filter(Event.category.ilike(category.strip()))
    if start_date:
        query = query.filter(Event.date_time >= ensure_utc(start_date))
    if end_date:
        query = query.filter(Event.date_time <= ensure_utc(end_date))
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.date_time.asc()).all()


def create_event(db: Session, payload: EventCreate) -> Event:
    existing = db.query(Event).filter(Event.event_code == payload.event_code).first()
    if existing:
        raise ConflictError(f"Event code '{payload.event_code}' already exists")

    data = payload.model_dump()
    data["date_time"] = ensure_utc(data["date_time"])
    if data["end_date_time"] is not None:
        data["end_date_time"] = ensure_utc(data["end_date_time"])
        if data["end_date_time"] <= data["date_time"]:
            raise ValidationError("Event end date and time must be after its start")
    data["ticket_price"] = data["ticket_price"].quantize(Decimal("0.01"))

    event = Event(**data)
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(f"Event code '{payload.event_code}' already exists")

    db.refresh(event)
    return event


def update_event(db: Session, event_id: int, payload: EventUpdate) -> Event:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Event not found")

    changes = payload.model_dump(exclude_unset=True)
    if changes.get("date_time") is None:
        changes.pop("date_time", None)
    if "event_code" in changes and changes["event_code"] != event.event_code:
        duplicate = db.query(Event).filter(Event.event_code == changes["event_code"]).first()
        if duplicate:
            raise ConflictError(f"Event code '{changes['event_code']}' already exists")

    if "date_time" in changes and changes["date_time"] is not None:
        changes["date_time"] = ensure_utc(changes["date_time"])
    if "end_date_time" in changes and changes["end_date_time"] is not None:
        changes["end_date_time"] = ensure_utc(changes["end_date_time"])
    resulting_start = changes.get("date_time", event.date_time)
    resulting_end = changes.get("end_date_time", event.end_date_time)
    if resulting_end is not None and ensure_utc(resulting_end) <= ensure_utc(resulting_start):
        raise ValidationError("Event end date and time must be after its start")
    if "ticket_price" in changes and changes["ticket_price"] is not None:
        changes["ticket_price"] = changes["ticket_price"].quantize(Decimal("0.01"))

    for field, value in changes.items():
        setattr(event, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("Event code already exists")

    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Event not found")

    has_active_bookings = (
        db.query(Booking)
        .filter(Booking.event_id == event_id, Booking.status == "confirmed")
        .first()
        is not None
    )
    if has_active_bookings:
        raise ConflictError("Cannot delete an event that has active confirmed bookings")

    db.query(Booking).filter(Booking.event_id == event_id).delete()
    db.delete(event)
    db.commit()
