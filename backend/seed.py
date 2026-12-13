from datetime import timedelta
from decimal import Decimal
from app.database import SessionLocal, init_db
from app.models import Event, User, utc_now
from app.security import hash_password


def seed() -> None:
    init_db()
    db = SessionLocal()

    if not db.query(User).filter(User.email == "admin@events.local").first():
        db.add(User(
            name="Box Office Admin",
            email="admin@events.local",
            password_hash=hash_password("admin123"),
            is_admin=True,
        ))

    if not db.query(User).filter(User.email == "user@events.local").first():
        db.add(User(
            name="Riya Sharma",
            email="user@events.local",
            password_hash=hash_password("user1234"),
            is_admin=False,
        ))

    now = utc_now()
    sample_events = [
        Event(
            event_code="JAZZ-209",
            name="Midnight Vinyl Sessions: Quartet Live",
            venue="The Blue Note Loft, Indiranagar",
            category="concert",
            date_time=now + timedelta(days=4, hours=5),
            end_date_time=now + timedelta(days=4, hours=8),
            ticket_price=Decimal("1200.00"),
            seats_available=42,
        ),
        Event(
            event_code="SYS-404",
            name="Distributed Systems & Go Unconference",
            venue="NIMHANS Convention Centre, Bengaluru",
            category="conference",
            date_time=now + timedelta(days=10, hours=2),
            end_date_time=now + timedelta(days=10, hours=8),
            ticket_price=Decimal("2499.00"),
            seats_available=18,
        ),
        Event(
            event_code="DERBY-11",
            name="Deccan Floodlight Cup: Semifinal II",
            venue="Kanteerava Arena",
            category="sports",
            date_time=now + timedelta(days=7, hours=6),
            end_date_time=now + timedelta(days=7, hours=9),
            ticket_price=Decimal("850.00"),
            seats_available=0,
        ),
        Event(
            event_code="STAGE-77",
            name="Waiting for Godot - Blackbox Edition",
            venue="Ranga Shankara Theatre",
            category="theatre",
            date_time=now + timedelta(days=16, hours=4),
            end_date_time=now + timedelta(days=16, hours=7),
            ticket_price=Decimal("600.00"),
            seats_available=25,
        ),
    ]

    for ev in sample_events:
        if not db.query(Event).filter(Event.event_code == ev.event_code).first():
            db.add(ev)

    db.commit()
    db.close()
    print("Database seeded successfully.")


if __name__ == "__main__":
    seed()
