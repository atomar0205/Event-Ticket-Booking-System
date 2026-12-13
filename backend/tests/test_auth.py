def test_register_and_login_flow(client):
    reg = client.post("/api/auth/register", json={
        "name": "Riya Sharma",
        "email": "Riya@Example.com",
        "password": "password123",
    })
    assert reg.status_code == 201
    body = reg.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "riya@example.com"
    assert body["user"]["is_admin"] is False

    # Case-insensitive duplicate email should fail
    dup = client.post("/api/auth/register", json={
        "name": "Riya Again",
        "email": "riya@example.com",
        "password": "password123",
    })
    assert dup.status_code == 409

    login = client.post("/api/auth/login", json={
        "email": "RIYA@EXAMPLE.COM",
        "password": "password123",
    })
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_register_rejects_invalid_email_and_short_password(client):
    bad_email = client.post("/api/auth/register", json={
        "name": "Riya",
        "email": "not-an-email",
        "password": "password123",
    })
    assert bad_email.status_code == 422

    short_pw = client.post("/api/auth/register", json={
        "name": "Riya",
        "email": "riya@example.com",
        "password": "123",
    })
    assert short_pw.status_code == 422


def test_login_rejects_wrong_password_and_unknown_user(client):
    client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123",
    })

    wrong_pw = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword",
    })
    assert wrong_pw.status_code == 401

    unknown = client.post("/api/auth/login", json={
        "email": "nobody@example.com",
        "password": "password123",
    })
    assert unknown.status_code == 401


def test_admin_registration_requires_enabled_signup_and_valid_invite(client, monkeypatch):
    from dataclasses import replace
    from app.config import settings
    from app.services import auth_service

    monkeypatch.setattr(auth_service, "settings", replace(
        settings,
        allow_admin_signup=True,
        admin_invite_code="private-invite",
    ))

    missing_invite = client.post("/api/auth/register", json={
        "name": "Admin Candidate",
        "email": "candidate@example.com",
        "password": "password123",
        "is_admin": True,
    })
    assert missing_invite.status_code == 403

    valid_invite = client.post("/api/auth/register", json={
        "name": "Admin Candidate",
        "email": "candidate@example.com",
        "password": "password123",
        "is_admin": True,
        "admin_invite_code": "private-invite",
    })
    assert valid_invite.status_code == 201
    assert valid_invite.json()["user"]["is_admin"] is True


def test_protected_endpoints_reject_missing_or_invalid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/bookings/me").status_code == 401
    assert client.get(
        "/api/events",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    ).status_code == 401
