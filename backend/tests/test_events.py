from datetime import timedelta
from app.models import utc_now


def test_admin_can_create_update_and_delete_event(client, admin_headers, user_headers):
    payload = {
        "event_code": "rock-01",
        "name": "Indie Live",
        "venue": "Fandom Bengaluru",
        "category": "concert",
        "date_time": (utc_now() + timedelta(days=8)).isoformat(),
        "ticket_price": 999.50,
        "seats_available": 50,
    }

    # Regular user cannot create
    assert client.post("/api/events", json=payload, headers=user_headers).status_code == 403

    # Admin creates and code is normalized uppercase
    created = client.post("/api/events", json=payload, headers=admin_headers)
    assert created.status_code == 201
    event = created.json()
    assert event["event_code"] == "ROCK-01"
    assert event["ticket_price"] == 999.5

    # Updating price and keeping same code works
    updated = client.put(
        f"/api/events/{event['id']}",
        json={"event_code": "ROCK-01", "ticket_price": 1250.25},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["ticket_price"] == 1250.25

    # Non-admin cannot update or delete
    assert client.put(f"/api/events/{event['id']}", json={"name": "Hack"}, headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event['id']}", headers=user_headers).status_code == 403

    # Admin deletes
    assert client.delete(f"/api/events/{event['id']}", headers=admin_headers).status_code == 204


def test_duplicate_event_code_rejected_on_create_and_update(client, admin_headers, create_sample_event):
    first = create_sample_event(event_code="UNIQ-1")
    second = create_sample_event(event_code="UNIQ-2")

    dup_create = client.post("/api/events", json={
        "event_code": "uniq-1",
        "name": "Duplicate",
        "venue": "Hall",
        "category": "concert",
        "date_time": (utc_now() + timedelta(days=4)).isoformat(),
        "ticket_price": 500,
        "seats_available": 10,
    }, headers=admin_headers)
    assert dup_create.status_code == 409

    dup_update = client.put(
        f"/api/events/{second['id']}",
        json={"event_code": first["event_code"]},
        headers=admin_headers,
    )
    assert dup_update.status_code == 409


def test_list_events_returns_only_upcoming_sorted(client, user_headers, create_sample_event):
    create_sample_event(event_code="PAST-1", date_time=(utc_now() - timedelta(hours=3)).isoformat())
    create_sample_event(event_code="LATER-2", date_time=(utc_now() + timedelta(days=10)).isoformat())
    create_sample_event(event_code="SOON-1", date_time=(utc_now() + timedelta(days=2)).isoformat())

    res = client.get("/api/events", headers=user_headers)
    assert res.status_code == 200
    codes = [ev["event_code"] for ev in res.json()]
    assert codes == ["SOON-1", "LATER-2"]


def test_search_events_by_name_venue_category_date_and_price(client, user_headers, create_sample_event):
    base = utc_now()
    create_sample_event(
        event_code="CONF-1",
        name="PyCon India",
        venue="NIMHANS Bengaluru",
        category="conference",
        date_time=(base + timedelta(days=5)).isoformat(),
        ticket_price=1500.0,
    )
    create_sample_event(
        event_code="SPORT-1",
        name="City Half Marathon",
        venue="Cubbon Park",
        category="sports",
        date_time=(base + timedelta(days=15)).isoformat(),
        ticket_price=450.0,
    )

    by_name = client.get("/api/events/search?name=pycon", headers=user_headers).json()
    assert [e["event_code"] for e in by_name] == ["CONF-1"]

    by_venue = client.get("/api/events/search?venue=cubbon", headers=user_headers).json()
    assert [e["event_code"] for e in by_venue] == ["SPORT-1"]

    by_price = client.get("/api/events/search?min_price=1000&max_price=2000", headers=user_headers).json()
    assert [e["event_code"] for e in by_price] == ["CONF-1"]

    start = (base + timedelta(days=10)).isoformat()
    end = (base + timedelta(days=20)).isoformat()
    by_date = client.get("/api/events/search", params={"start_date": start, "end_date": end}, headers=user_headers).json()
    assert [e["event_code"] for e in by_date] == ["SPORT-1"]

    invalid_range = client.get("/api/events/search?min_price=900&max_price=200", headers=user_headers)
    assert invalid_range.status_code == 400


def test_cannot_delete_event_with_active_confirmed_booking(client, admin_headers, user_headers, create_sample_event):
    ev = create_sample_event(event_code="LOCKED-1", seats_available=10)
    booked = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user_headers)
    assert booked.status_code == 201

    blocked = client.delete(f"/api/events/{ev['id']}", headers=admin_headers)
    assert blocked.status_code == 409

    # Once booking is cancelled, deleting event is allowed
    client.post(f"/api/bookings/{booked.json()['id']}/cancel", headers=user_headers)
    assert client.delete(f"/api/events/{ev['id']}", headers=admin_headers).status_code == 204
