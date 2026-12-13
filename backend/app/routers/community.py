import secrets
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, StrictInt
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..deps import get_current_user, require_admin
from ..exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationError
from ..models import (
    Booking,
    CityDemand,
    CityDemandInterest,
    Event,
    EventUnlock,
    EventUnlockVote,
    GroupPlan,
    GroupPlanMember,
    User,
    ensure_utc,
    utc_now,
)
from ..schemas import EventCreate
from ..services import event_service

router = APIRouter(prefix="/api/community", tags=["Community"])


class CityDemandCreate(BaseModel):
    event_name: str = Field(min_length=2, max_length=200)
    city: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=50)
    target_interests: StrictInt = Field(ge=2, le=10000)


class PublishDemandRequest(BaseModel):
    event_code: str = Field(min_length=2, max_length=50)
    venue: str = Field(min_length=2, max_length=200)
    date_time: datetime
    end_date_time: datetime
    ticket_price: Decimal = Field(ge=Decimal("0.00"))
    seats_available: StrictInt = Field(ge=0)


class GroupPlanCreate(BaseModel):
    event_id: StrictInt
    seats_goal: StrictInt = Field(default=4, ge=2, le=20)


class UnlockCreate(BaseModel):
    event_id: StrictInt
    title: str = Field(min_length=2, max_length=200)
    target_votes: StrictInt = Field(ge=2, le=10000)


def _demand_payload(db: Session, demand: CityDemand, user_id: int) -> dict:
    interests = db.query(CityDemandInterest).filter(CityDemandInterest.demand_id == demand.id).all()
    return {
        "id": demand.id,
        "event_name": demand.event_name,
        "city": demand.city,
        "category": demand.category,
        "target_interests": demand.target_interests,
        "interest_count": len(interests),
        "interested_by_me": any(row.user_id == user_id for row in interests),
        "status": demand.status,
        "event_id": demand.event_id,
        "created_at": demand.created_at,
    }


def _group_payload(db: Session, group: GroupPlan, user_id: int) -> dict:
    member_rows = (
        db.query(GroupPlanMember, User)
        .join(User, User.id == GroupPlanMember.user_id)
        .filter(GroupPlanMember.group_plan_id == group.id)
        .order_by(GroupPlanMember.joined_at.asc())
        .all()
    )
    booking_rows = (
        db.query(Booking)
        .filter(Booking.group_plan_id == group.id, Booking.status == "confirmed")
        .all()
    )
    member_bookings = {}
    for booking in booking_rows:
        entry = member_bookings.setdefault(booking.user_id, {"tickets": 0, "seats": []})
        entry["tickets"] += booking.tickets
        entry["seats"].extend(booking.seat_numbers)
    return {
        "id": group.id,
        "invite_code": group.invite_code,
        "event_id": group.event_id,
        "event_name": group.event.name,
        "event_date_time": group.event.date_time,
        "seats_goal": group.seats_goal,
        "is_member": any(membership.user_id == user_id for membership, _ in member_rows),
        "members": [
            {
                "user_id": membership.user_id,
                "name": member.name,
                "booked_tickets": int(member_bookings.get(membership.user_id, {}).get("tickets", 0)),
                "booked_seats": sorted(member_bookings.get(membership.user_id, {}).get("seats", [])),
            }
            for membership, member in member_rows
        ],
        "created_at": group.created_at,
    }


def _unlock_payload(db: Session, unlock: EventUnlock, user_id: int) -> dict:
    vote_count = db.query(EventUnlockVote).filter(EventUnlockVote.unlock_id == unlock.id).count()
    has_voted = db.query(EventUnlockVote).filter(
        EventUnlockVote.unlock_id == unlock.id,
        EventUnlockVote.user_id == user_id,
    ).first() is not None
    can_vote = db.query(Booking).filter(
        Booking.event_id == unlock.event_id,
        Booking.user_id == user_id,
        Booking.status == "confirmed",
    ).first() is not None
    return {
        "id": unlock.id,
        "event_id": unlock.event_id,
        "event_name": unlock.event.name,
        "title": unlock.title,
        "target_votes": unlock.target_votes,
        "vote_count": vote_count,
        "has_voted": has_voted,
        "can_vote": can_vote,
        "unlocked": vote_count >= unlock.target_votes,
    }


@router.get("/city-demands")
def list_city_demands(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    demands = db.query(CityDemand).options(joinedload(CityDemand.interests)).order_by(CityDemand.created_at.desc()).all()
    return [_demand_payload(db, demand, user.id) for demand in demands]


@router.post("/city-demands")
def create_city_demand(
    payload: CityDemandCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    demand = CityDemand(
        event_name=payload.event_name.strip(),
        city=payload.city.strip(),
        category=payload.category.strip().lower(),
        target_interests=payload.target_interests,
        created_by=user.id,
    )
    db.add(demand)
    db.flush()
    db.add(CityDemandInterest(demand_id=demand.id, user_id=user.id))
    db.commit()
    db.refresh(demand)
    return _demand_payload(db, demand, user.id)


@router.post("/city-demands/{demand_id}/toggle-interest")
def toggle_city_interest(
    demand_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    demand = db.query(CityDemand).filter(CityDemand.id == demand_id).first()
    if not demand:
        raise NotFoundError("City demand campaign not found")
    if demand.status == "published":
        raise ValidationError("This city demand has already become an event")

    existing = db.query(CityDemandInterest).filter(
        CityDemandInterest.demand_id == demand_id,
        CityDemandInterest.user_id == user.id,
    ).first()
    if existing:
        db.delete(existing)
    else:
        db.add(CityDemandInterest(demand_id=demand_id, user_id=user.id))
    db.commit()
    db.refresh(demand)
    return _demand_payload(db, demand, user.id)


@router.post("/city-demands/{demand_id}/publish")
def publish_city_demand(
    demand_id: int,
    payload: PublishDemandRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    demand = db.query(CityDemand).filter(CityDemand.id == demand_id).first()
    if not demand:
        raise NotFoundError("City demand campaign not found")
    count = db.query(CityDemandInterest).filter(CityDemandInterest.demand_id == demand_id).count()
    if count < demand.target_interests:
        raise ValidationError(f"This campaign needs {demand.target_interests - count} more interested fans")
    if demand.status == "published":
        raise ConflictError("This campaign has already been published")

    created_event = event_service.create_event(db, EventCreate(
        event_code=payload.event_code,
        name=demand.event_name,
        venue=payload.venue,
        category=demand.category,
        date_time=payload.date_time,
        end_date_time=payload.end_date_time,
        ticket_price=payload.ticket_price,
        seats_available=payload.seats_available,
    ))
    demand.status = "published"
    demand.event_id = created_event.id
    db.commit()
    return {"event_id": created_event.id, "event_name": created_event.name, "status": demand.status}


@router.get("/group-plans")
def list_group_plans(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    groups = db.query(GroupPlan).options(joinedload(GroupPlan.event)).order_by(GroupPlan.created_at.desc()).all()
    return [_group_payload(db, group, user.id) for group in groups]


@router.post("/group-plans")
def create_group_plan(
    payload: GroupPlanCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    event = db.query(Event).filter(Event.id == payload.event_id).first()
    if not event:
        raise NotFoundError("Event not found")
    if ensure_utc(event.date_time) <= utc_now():
        raise ValidationError("Cannot start a group plan for an event that has already started")

    group = GroupPlan(
        event_id=event.id,
        created_by=user.id,
        invite_code=secrets.token_urlsafe(8),
        seats_goal=payload.seats_goal,
    )
    db.add(group)
    db.flush()
    db.add(GroupPlanMember(group_plan_id=group.id, user_id=user.id))
    db.commit()
    db.refresh(group)
    return _group_payload(db, group, user.id)


@router.delete("/group-plans/{group_id}")
def delete_group_plan(
    group_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    group = db.query(GroupPlan).filter(GroupPlan.id == group_id).first()
    if not group:
        raise NotFoundError("Group plan not found")

    # Keep booked tickets intact while removing their association with this plan.
    db.query(Booking).filter(Booking.group_plan_id == group_id).update(
        {Booking.group_plan_id: None},
        synchronize_session=False,
    )
    db.delete(group)
    db.commit()
    return {"deleted": True}


@router.post("/group-plans/{invite_code}/join")
def join_group_plan(
    invite_code: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    group = db.query(GroupPlan).options(joinedload(GroupPlan.event)).filter(GroupPlan.invite_code == invite_code).first()
    if not group:
        raise NotFoundError("Group invite link is invalid")
    if ensure_utc(group.event.date_time) <= utc_now():
        raise ValidationError("This event has already started")

    member = db.query(GroupPlanMember).filter(
        GroupPlanMember.group_plan_id == group.id,
        GroupPlanMember.user_id == user.id,
    ).first()
    if not member:
        db.add(GroupPlanMember(group_plan_id=group.id, user_id=user.id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return _group_payload(db, group, user.id)


@router.get("/unlocks")
def list_unlocks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    unlocks = db.query(EventUnlock).options(joinedload(EventUnlock.event)).order_by(EventUnlock.created_at.desc()).all()
    return [_unlock_payload(db, unlock, user.id) for unlock in unlocks]


@router.post("/unlocks")
def create_unlock(
    payload: UnlockCreate,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    event = db.query(Event).filter(Event.id == payload.event_id).first()
    if not event:
        raise NotFoundError("Event not found")
    unlock = EventUnlock(
        event_id=event.id,
        title=payload.title.strip(),
        target_votes=payload.target_votes,
        created_by=user.id,
    )
    db.add(unlock)
    db.commit()
    db.refresh(unlock)
    return _unlock_payload(db, unlock, user.id)


@router.delete("/unlocks/{unlock_id}")
def delete_unlock(
    unlock_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    unlock = db.query(EventUnlock).filter(EventUnlock.id == unlock_id).first()
    if not unlock:
        raise NotFoundError("Unlock challenge not found")
    db.query(EventUnlockVote).filter(EventUnlockVote.unlock_id == unlock_id).delete(
        synchronize_session=False,
    )
    db.delete(unlock)
    db.commit()
    return {"deleted": True}


@router.post("/unlocks/{unlock_id}/vote")
def vote_for_unlock(
    unlock_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    unlock = db.query(EventUnlock).options(joinedload(EventUnlock.event)).filter(EventUnlock.id == unlock_id).first()
    if not unlock:
        raise NotFoundError("Unlock challenge not found")
    is_attendee = db.query(Booking).filter(
        Booking.event_id == unlock.event_id,
        Booking.user_id == user.id,
        Booking.status == "confirmed",
    ).first() is not None
    if not is_attendee:
        raise ForbiddenError("Only attendees with a confirmed ticket can vote")
    existing = db.query(EventUnlockVote).filter(
        EventUnlockVote.unlock_id == unlock_id,
        EventUnlockVote.user_id == user.id,
    ).first()
    if not existing:
        db.add(EventUnlockVote(unlock_id=unlock_id, user_id=user.id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return _unlock_payload(db, unlock, user.id)
