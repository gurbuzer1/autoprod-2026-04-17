import hashlib
import secrets
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import ApiKey, User

bearer_scheme = HTTPBearer(auto_error=True)


def hash_key(raw_key: str) -> str:
    """BLAKE2b hash of a raw API key using SECRET_KEY as the BLAKE2b key parameter."""
    secret_bytes = settings.SECRET_KEY.encode()
    # blake2b key must be 1–64 bytes
    key_bytes = secret_bytes[:64]
    return hashlib.blake2b(raw_key.encode(), key=key_bytes).hexdigest()


def generate_raw_key() -> str:
    """Generate a URL-safe random API key."""
    return secrets.token_urlsafe(32)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = None,
) -> User:
    raw_key = credentials.credentials
    key_hash = hash_key(raw_key)

    result = await db.execute(
        select(ApiKey).where(ApiKey.key_hash == key_hash)
    )
    api_key_row: Optional[ApiKey] = result.scalar_one_or_none()

    if api_key_row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    # Update last_used_at
    api_key_row.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    result2 = await db.execute(select(User).where(User.id == api_key_row.user_id))
    user = result2.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user
