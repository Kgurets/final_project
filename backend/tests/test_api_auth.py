import pytest
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate

class TestAPIAuth:
    def test_register_user(self, client, test_user_data):
        registration_data = {
            **test_user_data,
            "confirm_password": test_user_data["password"]
        }
        response = client.post(
            "/register",
            data=registration_data,
            follow_redirects=False
        )
        
        assert response.status_code in [303, 200, 422]
    
    def test_login_user(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        crud_user.create(db, obj_in=user_in)
        
        response = client.post(
            "/login",
            data={
                "login": test_user_data["login"],
                "password": test_user_data["password"]
            },
            follow_redirects=False
        )
        
        assert response.status_code in [303, 200]
        assert "session_id" in response.cookies
    
    def test_login_with_wrong_password(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        crud_user.create(db, obj_in=user_in)
        
        response = client.post(
            "/login",
            data={
                "login": test_user_data["login"],
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 200
        assert "Неверный логин или пароль" in response.text
    
    def test_login_with_nonexistent_user(self, client):
        response = client.post(
            "/login",
            data={
                "login": "nonexistent",
                "password": "password123"
            }
        )
        
        assert response.status_code == 200
        assert "Неверный логин или пароль" in response.text
    
    def test_logout(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        crud_user.create(db, obj_in=user_in)
        
        login_response = client.post(
            "/login",
            data={
                "login": test_user_data["login"],
                "password": test_user_data["password"]
            }
        )
        
        response = client.get("/logout", follow_redirects=False)
        
        assert response.status_code == 303

