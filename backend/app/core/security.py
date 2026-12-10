from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ROLE_PERMISSIONS = {
    "l1_l2_operator": {
        "read:dashboard", "read:batch", "read:incidents", "read:knowledge",
        "write:incident_notes", "query:knowledge",
    },
    "system_programmer": {
        "read:dashboard", "read:intelligence", "read:batch", "read:incidents",
        "read:capacity", "read:knowledge", "write:data", "run:analysis",
        "review:findings", "query:knowledge",
    },
    "capacity_engineer": {
        "read:dashboard", "read:intelligence", "read:batch", "read:capacity",
        "read:value", "read:knowledge", "write:data", "run:analysis",
        "review:findings", "query:knowledge",
    },
    "operations_manager": {
        "read:dashboard", "read:intelligence", "read:batch", "read:incidents",
        "read:capacity", "read:value", "read:reports", "read:knowledge",
        "read:impact", "run:analysis", "review:findings", "export:reports",
        "query:knowledge",
    },
    "service_delivery_manager": {
        "read:dashboard", "read:intelligence", "read:batch", "read:incidents",
        "read:capacity", "read:value", "read:modernization", "read:reports",
        "read:knowledge", "read:impact", "write:value_assumptions",
        "review:findings", "export:reports", "query:knowledge",
    },
    "enterprise_architect": {
        "read:dashboard", "read:intelligence", "read:capacity", "read:value",
        "read:modernization", "read:reports", "read:knowledge",
        "write:modernization", "run:analysis", "review:findings",
        "export:reports", "query:knowledge",
    },
    "modernization_consultant": {
        "read:dashboard", "read:intelligence", "read:batch", "read:capacity",
        "read:value", "read:modernization", "read:reports", "read:knowledge",
        "write:modernization", "write:value_assumptions", "run:analysis",
        "export:reports", "query:knowledge",
    },
    "executive": {
        "read:dashboard", "read:value", "read:modernization", "read:reports",
        "read:impact", "export:reports", "read:knowledge", "query:knowledge",
    },
    "platform_admin": {"*"},
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(
    subject: str,
    tenant_id: str,
    role: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {
        "sub": subject,
        "tenant_id": tenant_id,
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> Optional[dict[str, Any]]:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None


def has_permission(role: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role, set())
    return "*" in perms or permission in perms
