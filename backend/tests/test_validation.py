import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate

class TestValidation:
    def test_user_creation_validation_email(self, db):
        with pytest.raises(ValidationError):
            user_in = UserCreate(
                email="invalid-email",
                login="testuser",
                password="password123"
            )
    
    def test_user_creation_validation_login_length(self, db):
        with pytest.raises(ValidationError):
            user_in = UserCreate(
                email="test@example.com",
                login="ab",
                password="password123"
            )
    
    def test_user_creation_validation_password_length(self, db):
        with pytest.raises(ValidationError):
            user_in = UserCreate(
                email="test@example.com",
                login="testuser",
                password="short"
            )
    
    def test_duplicate_email_validation(self, db):
        user_in1 = UserCreate(
            email="duplicate@example.com",
            login="user1",
            password="password123"
        )
        crud_user.create(db, obj_in=user_in1)
        db.commit()
        
        user_in2 = UserCreate(
            email="duplicate@example.com",
            login="user2",
            password="password123"
        )
        
        with pytest.raises((IntegrityError, Exception)):
            crud_user.create(db, obj_in=user_in2)
            db.commit()
    
    def test_duplicate_login_validation(self, db):
        user_in1 = UserCreate(
            email="user1@example.com",
            login="duplicatelogin",
            password="password123"
        )
        crud_user.create(db, obj_in=user_in1)
        db.commit()
        
        user_in2 = UserCreate(
            email="user2@example.com",
            login="duplicatelogin",
            password="password123"
        )
        
        with pytest.raises((IntegrityError, Exception)):
            crud_user.create(db, obj_in=user_in2)
            db.commit()

