from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from app.models import Event, utc_now


def test_booking_validates_ticket_counts_without_mutating_seats(client, user_headers, create_sample_event):
    ev = create_sample_event(event_code="QTY-1", seats_available=5, ticket_price=400.0)

    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 0}, headers=user_headers).status_code == 400
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": -2}, headers=user_headers).status_code == 400
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1.5}, headers=user_headers).status_code == 422
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": True}, headers=user_headers).status_code == 422
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 6}, headers=user_headers).status_code == 400

    events = client.get("/api/events", headers=user_headers).json()
    assert events[0]["seats_available"] == 5


def test_booking_records_price_snapshot_and_updates_seats(client, admin_headers, user_headers, create_sample_event):
    ev = create_sample_event(event_code="SNAP-1", seats_available=10, ticket_price=333.33)

    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user_headers)
    assert res.status_code == 201
    booking = res.json()
    assert booking["tickets"] == 3
    assert booking["total_price"] == 999.99
    assert booking["status"] == "confirmed"
    assert booking["event"]["seats_available"] == 7

    # Price increase after booking must not change historical booking total_price
    client.put(f"/api/events/{ev['id']}", json={"ticket_price": 900.0}, headers=admin_headers)
    my_bookings = client.get("/api/bookings/me", headers=user_headers).json()
    assert len(my_bookings) == 1
    assert my_bookings[0]["total_price"] == 999.99


def test_cannot_book_past_event(client, user_headers, create_sample_event):
    ev = create_sample_event(
        event_code="PAST-BK",
        date_time=(utc_now() - timedelta(minutes=30)).isoformat(),
        seats_available=15,
    )
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user_headers)
    assert res.status_code == 400


def test_add_seats_admin_only_and_validation(client, admin_headers, user_headers, create_sample_event):
    ev = create_sample_event(event_code="SEAT-1", seats_available=10)

    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 20}, headers=user_headers).status_code == 403
    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 0}, headers=admin_headers).status_code == 400
    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 2.5}, headers=admin_headers).status_code == 422

    added = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 25}, headers=admin_headers)
    assert added.status_code == 200
    assert added.json()["seats_available"] == 35


def test_cancellation_rules_and_seat_restoration(client, user_headers, create_sample_event):
    ev = create_sample_event(event_code="CANC-1", seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 4}, headers=user_headers).json()

    # Another user cannot cancel or see this booking in /me
    other_token = client.post("/api/auth/register", json={
        "name": "Other User",
        "email": "other@test.com",
        "password": "password123",
    }).json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    assert client.get("/api/bookings/me", headers=other_headers).json() == []
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_headers).status_code == 403

    # Owner cancels -> seats restored
    cancelled = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert cancelled.json()["event"]["seats_available"] == 10

    # Double cancellation rejected and seats do not increase again
    again = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert again.status_code == 400
    events = client.get("/api/events", headers=user_headers).json()
    assert events[0]["seats_available"] == 10


def test_cannot_cancel_booking_after_event_starts(client, db_session, user_headers, create_sample_event):
    ev = create_sample_event(event_code="START-1", seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user_headers).json()

    # Move event start time into the past directly in DB
    db_event = db_session.query(Event).filter(Event.id == ev["id"]).first()
    db_event.date_time = utc_now() - timedelta(minutes=5)
    db_session.commit()

    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)
    assert res.status_code == 400


def test_concurrent_bookings_never_oversell_seats(client, user_headers, create_sample_event):
    ev = create_sample_event(event_code="RACE-1", seats_available=5)

    def attempt_book(_idx):
        response = client.post(
            f"/api/events/{ev['id']}/book",
            json={"tickets": 2},
            headers=user_headers,
        )
        return response.status_code, response.text

    with ThreadPoolExecutor(max_workers=6) as pool:
        responses = list(pool.map(attempt_book, range(6)))

    statuses = [status for status, _body in responses]
    assert statuses.count(201) == 2, responses
    assert statuses.count(400) == 4

    remaining = client.get("/api/events", headers=user_headers).json()[0]["seats_available"]
    assert remaining == 1
