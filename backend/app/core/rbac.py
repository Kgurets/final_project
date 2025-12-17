from typing import Optional
from backend.app.models.user import User

def is_admin(user: Optional[User]) -> bool:
    """Check if user has admin role."""
    if not user:
        return False
    return user.role == "admin"

def is_owner_or_admin(user: Optional[User], owner_id: int) -> bool:
    """Check if user is the owner or an admin."""
    if not user:
        return False
    return user.id == owner_id or user.role == "admin"

def require_admin(user: Optional[User]) -> bool:
    """Require admin role, raise exception if not."""
    if not is_admin(user):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Требуются права администратора"
        )
    return True

def require_owner_or_admin(user: Optional[User], owner_id: int) -> bool:
    """Require owner or admin, raise exception if not."""
    if not is_owner_or_admin(user, owner_id):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав доступа"
        )
    return True

