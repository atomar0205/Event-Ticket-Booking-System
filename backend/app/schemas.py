from datetime import datetime
from decimal import Decimal
from typing import Optional
from email_validator import validate_email
from pydantic import BaseModel, EmailStr, Field, StrictInt, field_serializer, field_validator


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    is_admin: bool = False
    admin_invite_code: Optional[str] = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 characters")
        return cleaned


class LoginRequest(BaseModel):
    # The seeded demo accounts use the reserved .local domain. EmailStr rejects
    # reserved domains even when they are only used for local development.
    email: str = Field(json_schema_extra={"format": "email"})
    password: str = Field(min_length=1)

    @field_validator("email", mode="before")
    @classmethod
    def validate_login_email(cls, value: str) -> str:
        if not isinstance(value, str):
            return value

        normalized = value.strip().lower()
        local_part, separator, domain = normalized.rpartition("@")
        candidate = (
            f"{local_part}@{domain[:-6]}.example.com"
            if separator and domain.endswith(".local")
            else normalized
        )
        validated = validate_email(candidate, check_deliverability=False)
        if separator and domain.endswith(".local"):
            return normalized
        return validated.normalized


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_admin: bool

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class EventCreate(BaseModel):
    event_code: str = Field(min_length=2, max_length=50)
    name: str = Field(min_length=2, max_length=200)
    venue: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=50)
    date_time: datetime
    end_date_time: Optional[datetime] = None
    ticket_price: Decimal = Field(ge=Decimal("0.00"))
    seats_available: StrictInt = Field(ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) < 2:
            raise ValueError("Event code must be at least 2 characters")
        return cleaned

    @field_validator("name", "venue", "category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Field must be at least 2 characters")
        return cleaned


class EventUpdate(BaseModel):
    event_code: Optional[str] = Field(default=None, min_length=2, max_length=50)
    name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    venue: Optional[str] = Field(default=None, min_length=2, max_length=200)
    category: Optional[str] = Field(default=None, min_length=2, max_length=50)
    date_time: Optional[datetime] = None
    end_date_time: Optional[datetime] = None
    ticket_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    seats_available: Optional[StrictInt] = Field(default=None, ge=0)

    @field_validator("event_code")
    @classmethod
    def normalize_code(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if len(cleaned) < 2:
            raise ValueError("Event code must be at least 2 characters")
        return cleaned

    @field_validator("name", "venue", "category")
    @classmethod
    def strip_optional_text(cls, value: Optional[str]) -> Optional[str]:
        return value.strip() if value is not None else None


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    end_date_time: Optional[datetime] = None
    ticket_price: Decimal
    seats_available: int

    model_config = {"from_attributes": True}

    @field_serializer("ticket_price")
    def serialize_price(self, value: Decimal) -> float:
        return float(value)


class BookTicketsRequest(BaseModel):
    tickets: StrictInt
    seat_numbers: Optional[list[StrictInt]] = None
    group_code: Optional[str] = Field(default=None, max_length=32)

    @field_validator("seat_numbers")
    @classmethod
    def validate_selected_seats(cls, value: Optional[list[int]]) -> Optional[list[int]]:
        if value is None:
            return None
        if any(seat < 1 for seat in value):
            raise ValueError("Seat numbers must be positive")
        if len(value) != len(set(value)):
            raise ValueError("A seat can only be selected once")
        return value


class AddSeatsRequest(BaseModel):
    seats: StrictInt


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
    event: EventResponse
    seat_numbers: list[int]
    group_plan_id: Optional[int] = None

    model_config = {"from_attributes": True}

    @field_serializer("total_price")
    def serialize_total_price(self, value: Decimal) -> float:
        return float(value)
