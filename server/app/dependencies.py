from app.models import User, UserSession
from app.db import get_session
from typing import Annotated
from fastapi import Depends, Cookie, HTTPException, status  
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.security import hash_token

async def get_current_user(
        db: Annotated[AsyncSession, Depends(get_session)], 
        session: Annotated[str | None, Cookie()] = None
    ) -> User:
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )
    hashed = hash_token(session)
    user = await db.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(
            UserSession.token_hash == hashed, 
            UserSession.expires_at > func.now(),
        )
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]