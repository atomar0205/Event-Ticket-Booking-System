from datetime import timedelta
from dataclasses import replace
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.config import settings
from app.main import app
from app.models import utc_now
from app.services import auth_service

TEST_DB_URL = "sqlite:///./test_event_tickets.db"
test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False, "timeout": 15},
)


@event.listens_for(test_engine, "connect")
def _sqlite_pragmas(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_headers(client, monkeypatch):
    test_settings = replace(
        settings,
        allow_admin_signup=True,
        admin_invite_code="test-only-admin-invite",
    )
    monkeypatch.setattr(auth_service, "settings", test_settings)
    res = client.post("/api/auth/register", json={
        "name": "Admin User",
        "email": "admin@test.com",
        "password": "password123",
        "is_admin": True,
        "admin_invite_code": "test-only-admin-invite",
    })
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def user_headers(client):
    res = client.post("/api/auth/register", json={
        "name": "Regular User",
        "email": "user@test.com",
        "password": "password123",
        "is_admin": False,
    })
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def create_sample_event(client, admin_headers):
    def _factory(**overrides):
        payload = {
            "event_code": "EVT-100",
            "name": "Evening Quartet",
            "venue": "Town Hall",
            "category": "concert",
            "date_time": (utc_now() + timedelta(days=5)).isoformat(),
            "ticket_price": 750.0,
            "seats_available": 20,
            **overrides,
        }
        res = client.post("/api/events", json=payload, headers=admin_headers)
        assert res.status_code == 201, res.text
        return res.json()

    return _factory
