from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..config import settings
from ..exceptions import ConflictError, ForbiddenError, UnauthorizedError
from ..models import User
from ..schemas import LoginRequest, RegisterRequest
from ..security import create_token, hash_password, verify_password


def register_user(db: Session, payload: RegisterRequest) -> tuple[str, User]:
    email = payload.email.strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise ConflictError("An account with this email already exists")

    grant_admin = False
    if payload.is_admin:
        valid_invite = (
            payload.admin_invite_code is not None
            and payload.admin_invite_code == settings.admin_invite_code
        )
        if not settings.allow_admin_signup:
            raise ForbiddenError("Admin registration is disabled")
        if not valid_invite:
            raise ForbiddenError("Valid admin invite code is required to register an admin account")
        grant_admin = True

    user = User(
        name=payload.name,
        email=email,
        password_hash=hash_password(payload.password),
        is_admin=grant_admin,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("An account with this email already exists")

    db.refresh(user)
    token = create_token(user.id, user.is_admin)
    return token, user


def authenticate_user(db: Session, payload: LoginRequest) -> tuple[str, User]:
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")

    token = create_token(user.id, user.is_admin)
    return token, user
