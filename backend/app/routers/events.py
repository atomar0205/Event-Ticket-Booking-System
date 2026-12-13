from datetime import datetime
from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_admin
from ..models import User
from ..schemas import EventCreate, EventResponse, EventUpdate
from ..services import event_service

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("", response_model=list[EventResponse])
def get_events(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return event_service.list_upcoming_events(db)


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: Optional[str] = Query(default=None),
    venue: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    min_price: Optional[Decimal] = Query(default=None, ge=Decimal("0.00")),
    max_price: Optional[Decimal] = Query(default=None, ge=Decimal("0.00")),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
    )


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def add_event(
    payload: EventCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return event_service.create_event(db, payload)


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return event_service.update_event(db, event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    event_service.delete_event(db, event_id)
