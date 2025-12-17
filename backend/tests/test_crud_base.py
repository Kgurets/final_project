import pytest
from backend.app.crud.crud_base import CRUDBase
from backend.app.models.user import User
from backend.app.schemas.user import UserCreate, UserUpdate
from backend.app.crud.user import CRUDUser

class TestCRUDBase:
    def test_get(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = CRUDUser(User).create(db, obj_in=user_in)
        
        retrieved = CRUDUser(User).get(db, user.id)
        
        assert retrieved is not None
        assert retrieved.id == user.id
    
    def test_get_not_found(self, db):
        result = CRUDUser(User).get(db, 99999)
        assert result is None
    
    def test_get_multi(self, db):
        for i in range(3):
            user_in = UserCreate(
                email=f"user{i}@example.com",
                login=f"user{i}",
                password="password123"
            )
            CRUDUser(User).create(db, obj_in=user_in)
        
        users = CRUDUser(User).get_multi(db, skip=0, limit=10)
        assert len(users) >= 3
    
    def test_get_multi_with_pagination(self, db):
        for i in range(5):
            user_in = UserCreate(
                email=f"pag{i}@example.com",
                login=f"pag{i}",
                password="password123"
            )
            CRUDUser(User).create(db, obj_in=user_in)
        
        users = CRUDUser(User).get_multi(db, skip=2, limit=2)
        assert len(users) == 2
    
    def test_update(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = CRUDUser(User).create(db, obj_in=user_in)
        
        update_data = UserUpdate(email="updated@example.com")
        updated = CRUDUser(User).update(db, db_obj=user, obj_in=update_data)
        
        assert updated.email == "updated@example.com"
    
    def test_remove(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = CRUDUser(User).create(db, obj_in=user_in)
        user_id = user.id
        
        removed = CRUDUser(User).remove(db, id=user_id)
        
        assert removed is not None
        assert removed.id == user_id
        
        retrieved = CRUDUser(User).get(db, user_id)
        assert retrieved is None
    
    def test_remove_not_found(self, db):
        result = CRUDUser(User).remove(db, id=99999)
        assert result is None

