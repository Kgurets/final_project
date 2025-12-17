import pytest
from fastapi import HTTPException
from backend.app.core.rbac import is_admin, is_owner_or_admin, require_admin, require_owner_or_admin
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate

class TestRBAC:
    def test_is_admin_with_admin_user(self, db):
        user_in = UserCreate(
            email="admin@example.com",
            login="admin",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        user.role = "admin"
        db.commit()
        db.refresh(user)
        
        assert is_admin(user) is True
    
    def test_is_admin_with_regular_user(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        assert is_admin(user) is False
    
    def test_is_admin_with_none(self):
        assert is_admin(None) is False
    
    def test_is_owner_or_admin_as_owner(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        assert is_owner_or_admin(user, user.id) is True
    
    def test_is_owner_or_admin_as_admin(self, db):
        admin_in = UserCreate(
            email="admin@example.com",
            login="admin",
            password="password123"
        )
        admin = crud_user.create(db, obj_in=admin_in)
        admin.role = "admin"
        
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        db.commit()
        db.refresh(admin)
        
        assert is_owner_or_admin(admin, user.id) is True
    
    def test_is_owner_or_admin_as_other_user(self, db):
        user1_in = UserCreate(
            email="user1@example.com",
            login="user1",
            password="password123"
        )
        user1 = crud_user.create(db, obj_in=user1_in)
        
        user2_in = UserCreate(
            email="user2@example.com",
            login="user2",
            password="password123"
        )
        user2 = crud_user.create(db, obj_in=user2_in)
        
        assert is_owner_or_admin(user1, user2.id) is False
    
    def test_require_admin_with_admin(self, db):
        user_in = UserCreate(
            email="admin@example.com",
            login="admin",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        user.role = "admin"
        db.commit()
        db.refresh(user)
        
        assert require_admin(user) is True
    
    def test_require_admin_with_regular_user(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        with pytest.raises(HTTPException):
            require_admin(user)
    
    def test_require_owner_or_admin_as_owner(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        assert require_owner_or_admin(user, user.id) is True
    
    def test_require_owner_or_admin_as_other_user(self, db):
        user1_in = UserCreate(
            email="user1@example.com",
            login="user1",
            password="password123"
        )
        user1 = crud_user.create(db, obj_in=user1_in)
        
        user2_in = UserCreate(
            email="user2@example.com",
            login="user2",
            password="password123"
        )
        user2 = crud_user.create(db, obj_in=user2_in)
        
        with pytest.raises(HTTPException):
            require_owner_or_admin(user1, user2.id)

