from datetime import timedelta
from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

connect_args = (
    {"check_same_thread": False, "timeout": 15}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(settings.database_url, connect_args=connect_args)

if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _configure_sqlite(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    from .models import Booking, Event, SeatReservation, ensure_utc  # noqa: F401

    Base.metadata.create_all(bind=engine)

    booking_columns = {column["name"] for column in inspect(engine).get_columns("bookings")}
    if "group_plan_id" not in booking_columns:
        with engine.begin() as connection:
            connection.execute(text(
                "ALTER TABLE bookings ADD COLUMN group_plan_id INTEGER "
                "REFERENCES group_plans(id)"
            ))

    event_columns = {column["name"] for column in inspect(engine).get_columns("events")}
    if "end_date_time" not in event_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE events ADD COLUMN end_date_time DATETIME"))

    # Backfill seat assignments for bookings created before the seat map existed.
    db = SessionLocal()
    try:
        for event_row in db.query(Event).all():
            if event_row.end_date_time is None:
                event_row.end_date_time = ensure_utc(event_row.date_time) + timedelta(hours=2)
            active_bookings = (
                db.query(Booking)
                .filter(Booking.event_id == event_row.id, Booking.status == "confirmed")
                .order_by(Booking.id.asc())
                .all()
            )
            capacity = event_row.seats_available + sum(booking.tickets for booking in active_bookings)
            occupied = {
                reservation.seat_number
                for reservation in db.query(SeatReservation)
                .filter(SeatReservation.event_id == event_row.id)
                .all()
            }
            free_numbers = iter(number for number in range(1, capacity + 1) if number not in occupied)

            for booking in active_bookings:
                assigned = len(booking.seat_reservations)
                for _ in range(max(0, booking.tickets - assigned)):
                    try:
                        seat_number = next(free_numbers)
                    except StopIteration:
                        break
                    db.add(SeatReservation(
                        event_id=event_row.id,
                        booking_id=booking.id,
                        seat_number=seat_number,
                    ))
                    occupied.add(seat_number)

        db.commit()
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
