from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_admin
from ..models import User
from ..schemas import AddSeatsRequest, BookingResponse, BookTicketsRequest, EventResponse
from ..services import booking_service

router = APIRouter(tags=["Bookings"])


@router.get("/api/events/{event_id}/seats", response_model=list[int])
def available_event_seats(
    event_id: int,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.list_available_seats(db, event_id=event_id)


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    payload: BookTicketsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.book_tickets(
        db,
        event_id=event_id,
        user=user,
        tickets=payload.tickets,
        seat_numbers=payload.seat_numbers,
        group_code=payload.group_code,
    )


@router.post("/api/events/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: int,
    payload: AddSeatsRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return booking_service.add_seats(db, event_id=event_id, seats=payload.seats)


@router.get("/api/bookings/me", response_model=list[BookingResponse])
def my_bookings(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.list_user_bookings(db, user_id=user.id)


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.cancel_booking(db, booking_id=booking_id, user=user)
