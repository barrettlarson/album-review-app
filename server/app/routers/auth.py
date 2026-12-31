import secrets
import asyncio
from typing import Annotated
from datetime import datetime, timezone
from app.models import User, UserSession
from app.db import get_session
from app.dependencies import CurrentUser
from app.security import hash_token, SESSION_TTL
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi import Depends, APIRouter, HTTPException, Response, Cookie, status
from sqlalchemy import select
from pwdlib import PasswordHash
from app.schemas import LoginRequest, SignupRequest, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])
password_hasher = PasswordHash.recommended()  

@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(req: SignupRequest, db: AsyncSession = Depends(get_session)):
    existing_user = await db.scalar(select(User).where(User.username == req.username))
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="username already exists",
        )

    new_user = User(
        username=req.username,
        password_hash=await asyncio.to_thread(password_hasher.hash, req.password)
    )
    db.add(new_user)
    try: 
        await db.commit()
        await db.refresh(new_user)
        return new_user
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="username already exists"
        )

@router.post("/login", response_model=UserOut)
async def login(req: LoginRequest, response: Response, db: AsyncSession = Depends(get_session)):
    user = await db.scalar(select(User).where(User.username == req.username))

    if not user or not await asyncio.to_thread(password_hasher.verify, req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid username or password",
        )

    token = secrets.token_urlsafe(32)
    response.set_cookie(
        "session",
        token, 
        httponly=True, 
        secure=True, 
        samesite="lax",
        max_age=int(SESSION_TTL.total_seconds()),
    )
    
    db_session = UserSession(
        token_hash=hash_token(token),
        user_id=user.id,
        expires_at=datetime.now(timezone.utc) + SESSION_TTL
    )
    db.add(db_session)
    await db.commit()
    return user

@router.post("/logout")
async def logout(response: Response, db: AsyncSession = Depends(get_session), session: Annotated[str | None, Cookie()] = None):
    if session:
        db_session = await db.scalar(select(UserSession).where(UserSession.token_hash == hash_token(session)))
        if db_session:
            await db.delete(db_session)
            await db.commit()
    response.delete_cookie("session")

@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser):
    return user