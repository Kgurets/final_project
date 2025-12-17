import pytest
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate, UserUpdate
from backend.app.models.user import User

class TestCRUDUser:
    def test_create_user(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        assert user.id is not None
        assert user.email == test_user_data["email"]
        assert user.login == test_user_data["login"]
        assert user.hashed_password != test_user_data["password"]
        assert user.is_active is True
        assert user.role == "user"
    
    def test_get_user_by_id(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        
        retrieved_user = crud_user.get(db, created_user.id)
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.email == test_user_data["email"]
    
    def test_get_user_by_email(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        
        retrieved_user = crud_user.get_by_email(db, email=test_user_data["email"])
        
        assert retrieved_user is not None
        assert retrieved_user.email == test_user_data["email"]
    
    def test_get_user_by_login(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        
        retrieved_user = crud_user.get_by_login(db, login=test_user_data["login"])
        
        assert retrieved_user is not None
        assert retrieved_user.login == test_user_data["login"]
    
    def test_update_user(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        
        update_data = UserUpdate(email="newemail@example.com", login="newlogin")
        updated_user = crud_user.update(db, db_obj=created_user, obj_in=update_data)
        
        assert updated_user.email == "newemail@example.com"
        assert updated_user.login == "newlogin"
    
    def test_update_user_password(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        old_hash = created_user.hashed_password
        
        update_data = UserUpdate(password="newpassword123")
        updated_user = crud_user.update(db, db_obj=created_user, obj_in=update_data)
        
        assert updated_user.hashed_password != old_hash
        assert updated_user.hashed_password != "newpassword123"
    
    def test_remove_user(self, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        created_user = crud_user.create(db, obj_in=user_in)
        user_id = created_user.id
        
        removed_user = crud_user.remove(db, id=user_id)
        
        assert removed_user is not None
        assert removed_user.id == user_id
        
        retrieved_user = crud_user.get(db, user_id)
        assert retrieved_user is None
    
    def test_get_multi_users(self, db):
        for i in range(5):
            user_in = UserCreate(
                email=f"user{i}@example.com",
                login=f"user{i}",
                password="password123"
            )
            crud_user.create(db, obj_in=user_in)
        
        users = crud_user.get_multi(db, skip=0, limit=10)
        
        assert len(users) == 5

