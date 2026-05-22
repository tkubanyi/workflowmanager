from typing import Any

from fastapi import HTTPException, Request
from itsdangerous import BadSignature, URLSafeSerializer

from app.config import SECRET_KEY, SESSION_COOKIE
from app.models import Portal, Role, SessionUser, User

SERIALIZER = URLSafeSerializer(SECRET_KEY, salt="rem-portal-session")

USERS: list[User] = [
    User(
        username="admin",
        password="admin123",
        role=Role.ADMIN,
        display_name="Portal Administrator",
    ),
    User(
        username="analyst",
        password="analyst123",
        role=Role.ANALYST,
        display_name="Finance Analyst",
    ),
]


def authenticate(username: str, password: str) -> User | None:
    for user in USERS:
        if user.username == username and user.password == password:
            return user
    return None


def create_session_token(user: User, portal: Portal) -> str:
    payload = {
        "username": user.username,
        "role": user.role.value,
        "portal": portal.value,
        "display_name": user.display_name,
    }
    return SERIALIZER.dumps(payload)


def decode_session_token(token: str) -> SessionUser | None:
    try:
        data: dict[str, Any] = SERIALIZER.loads(token)
        return SessionUser(
            username=data["username"],
            role=Role(data["role"]),
            portal=Portal(data["portal"]),
            display_name=data["display_name"],
        )
    except (BadSignature, KeyError, ValueError):
        return None


def get_session_user(request: Request) -> SessionUser | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    return decode_session_token(token)


def require_user(request: Request, roles: list[Role] | None = None) -> SessionUser:
    user = get_session_user(request)
    if not user:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    if roles and user.role not in roles:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return user
