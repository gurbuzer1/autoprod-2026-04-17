from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, ApiKey
from app.auth import generate_raw_key, hash_key
from app.schemas import RegisterRequest, RegisterResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check duplicate email
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(email=payload.email)
    db.add(user)
    await db.flush()  # get user.id

    raw_key = generate_raw_key()
    api_key = ApiKey(user_id=user.id, key_hash=hash_key(raw_key), label="default")
    db.add(api_key)
    await db.commit()
    await db.refresh(user)

    return RegisterResponse(user_id=user.id, api_key=raw_key, email=user.email)
