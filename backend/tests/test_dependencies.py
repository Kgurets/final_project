import pytest
from fastapi import HTTPException
from backend.app.api.dependencies import get_current_user_from_session, get_current_user_optional, require_auth, sessions_db
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate
from unittest.mock import Mock

class TestDependencies:
    def test_get_current_user_from_session_with_valid_session(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        session_id = "test_session_123"
        sessions_db[session_id] = user.id
        
        request = Mock()
        result = get_current_user_from_session(request, session_id=session_id, db=db)
        
        assert result is not None
        assert result.id == user.id
        assert result.email == user.email
        
        del sessions_db[session_id]
    
    def test_get_current_user_from_session_with_no_session(self, db):
        request = Mock()
        result = get_current_user_from_session(request, session_id=None, db=db)
        
        assert result is None
    
    def test_get_current_user_from_session_with_invalid_session(self, db):
        request = Mock()
        result = get_current_user_from_session(request, session_id="invalid_session", db=db)
        
        assert result is None
    
    def test_get_current_user_optional(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        session_id = "test_session_456"
        sessions_db[session_id] = user.id
        
        request = Mock()
        result = get_current_user_optional(request, session_id=session_id, db=db)
        
        assert result is not None
        assert result.id == user.id
        
        del sessions_db[session_id]
    
    def test_require_auth_with_valid_user(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        session_id = "test_session_789"
        sessions_db[session_id] = user.id
        
        request = Mock()
        result = require_auth(request, session_id=session_id, db=db)
        
        assert result is not None
        assert result.id == user.id
        
        del sessions_db[session_id]
    
    def test_require_auth_without_session(self, db):
        request = Mock()
        
        with pytest.raises(HTTPException) as exc_info:
            require_auth(request, session_id=None, db=db)
        
        assert exc_info.value.status_code == 401
        assert "Требуется авторизация" in str(exc_info.value.detail)

