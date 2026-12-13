from datetime import datetime, timezone
from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import relationship
from .database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    bookings = relationship("Booking", back_populates="user")


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("ticket_price >= 0", name="ck_events_ticket_price_non_negative"),
        CheckConstraint("seats_available >= 0", name="ck_events_seats_non_negative"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), index=True, nullable=False)
    venue = Column(String(200), index=True, nullable=False)
    category = Column(String(50), index=True, nullable=False)
    date_time = Column(DateTime(timezone=True), index=True, nullable=False)
    end_date_time = Column(DateTime(timezone=True), nullable=True)
    ticket_price = Column(Numeric(10, 2), nullable=False)
    seats_available = Column(Integer, nullable=False)

    bookings = relationship("Booking", back_populates="event")


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="ck_bookings_tickets_positive"),
        CheckConstraint("total_price >= 0", name="ck_bookings_total_price_non_negative"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), index=True, nullable=False)
    tickets = Column(Integer, nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    booked_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    status = Column(String(20), default="confirmed", nullable=False)
    group_plan_id = Column(Integer, ForeignKey("group_plans.id"), index=True, nullable=True)

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
    seat_reservations = relationship("SeatReservation", back_populates="booking", cascade="all, delete-orphan")
    group_plan = relationship("GroupPlan", back_populates="bookings")

    @property
    def seat_numbers(self) -> list[int]:
        return sorted(reservation.seat_number for reservation in self.seat_reservations)


class SeatReservation(Base):
    __tablename__ = "seat_reservations"
    __table_args__ = (
        UniqueConstraint("event_id", "seat_number", name="uq_event_seat_number"),
        CheckConstraint("seat_number >= 1", name="ck_seat_number_positive"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), index=True, nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), index=True, nullable=False)
    seat_number = Column(Integer, nullable=False)

    booking = relationship("Booking", back_populates="seat_reservations")


class CityDemand(Base):
    __tablename__ = "city_demands"

    id = Column(Integer, primary_key=True, index=True)
    event_name = Column(String(200), nullable=False)
    city = Column(String(120), index=True, nullable=False)
    category = Column(String(50), nullable=False)
    target_interests = Column(Integer, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(20), default="open", nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    interests = relationship("CityDemandInterest", back_populates="demand", cascade="all, delete-orphan")


class CityDemandInterest(Base):
    __tablename__ = "city_demand_interests"
    __table_args__ = (UniqueConstraint("demand_id", "user_id", name="uq_demand_interest_user"),)

    id = Column(Integer, primary_key=True, index=True)
    demand_id = Column(Integer, ForeignKey("city_demands.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    demand = relationship("CityDemand", back_populates="interests")


class GroupPlan(Base):
    __tablename__ = "group_plans"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    invite_code = Column(String(32), unique=True, index=True, nullable=False)
    seats_goal = Column(Integer, default=4, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    event = relationship("Event")
    members = relationship("GroupPlanMember", back_populates="group_plan", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="group_plan")


class GroupPlanMember(Base):
    __tablename__ = "group_plan_members"
    __table_args__ = (UniqueConstraint("group_plan_id", "user_id", name="uq_group_plan_member"),)

    id = Column(Integer, primary_key=True, index=True)
    group_plan_id = Column(Integer, ForeignKey("group_plans.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    joined_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    group_plan = relationship("GroupPlan", back_populates="members")


class EventUnlock(Base):
    __tablename__ = "event_unlocks"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    target_votes = Column(Integer, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    event = relationship("Event")
    votes = relationship("EventUnlockVote", back_populates="unlock", cascade="all, delete-orphan")


class EventUnlockVote(Base):
    __tablename__ = "event_unlock_votes"
    __table_args__ = (UniqueConstraint("unlock_id", "user_id", name="uq_event_unlock_vote_user"),)

    id = Column(Integer, primary_key=True, index=True)
    unlock_id = Column(Integer, ForeignKey("event_unlocks.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    unlock = relationship("EventUnlock", back_populates="votes")
