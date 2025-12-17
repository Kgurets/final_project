from typing import Optional
from fastapi import Request, HTTPException, status, Cookie, Depends
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.models.user import User
import uuid

sessions_db = {}

def get_current_user_from_session(
    request: Request,
    session_id: Optional[str] = Cookie(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not session_id:
        return None
    
    if session_id not in sessions_db:
        return None
    
    user_id = sessions_db[session_id]
    if not user_id:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        if session_id in sessions_db:
            del sessions_db[session_id]
        return None
    
    return user

def get_current_user_optional(
    request: Request,
    session_id: Optional[str] = Cookie(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    return get_current_user_from_session(request, session_id, db)

def require_auth(
    request: Request,
    session_id: Optional[str] = Cookie(None),
    db: Session = Depends(get_db)
) -> User:
    user = get_current_user_from_session(request, session_id, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация"
        )
    return user

