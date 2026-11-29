"""Authentication and authorization (moved out of server.py)."""
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext

from app.config import Config
from app.models import User
from app.repositories import user_repo

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_token(user_id: str, username: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm=Config.ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        user_doc = await user_repo.find_by_id(user_id)
        if not user_doc:
            raise HTTPException(status_code=401, detail="User not found")

        return User(**user_doc)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_admin(user: User) -> None:
    """Reject the request unless the authenticated user is an administrator."""
    if user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")

def teacher_scope_query(user: User, teacher_id: Optional[str]) -> dict:
    """Mongo filter for per-teacher data: teachers see only their own records,
    an admin may optionally filter by teacher_id."""
    query = {}
    if user.role == 'teacher':
        query["teacher_id"] = user.id
    elif teacher_id:
        query["teacher_id"] = teacher_id
    return query
