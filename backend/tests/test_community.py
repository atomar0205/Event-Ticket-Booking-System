from datetime import timedelta

from app.models import Booking, utc_now


def test_only_admin_can_delete_group_plan_and_bookings_are_preserved(
    client,
    admin_headers,
    user_headers,
    create_sample_event,
    db_session,
):
    event = create_sample_event(
        event_code="GROUP-DELETE",
        date_time=(utc_now() + timedelta(days=8)).isoformat(),
        seats_available=8,
    )
    group = client.post(
        "/api/community/group-plans",
        json={"event_id": event["id"], "seats_goal": 3},
        headers=user_headers,
    )
    assert group.status_code == 200

    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2, "group_code": group.json()["invite_code"]},
        headers=user_headers,
    )
    assert booking.status_code == 201

    path = f"/api/community/group-plans/{group.json()['id']}"
    assert client.delete(path, headers=user_headers).status_code == 403
    deleted = client.delete(path, headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": True}

    db_session.expire_all()
    stored_booking = db_session.query(Booking).filter(Booking.id == booking.json()["id"]).first()
    assert stored_booking is not None
    assert stored_booking.status == "confirmed"
    assert stored_booking.group_plan_id is None
