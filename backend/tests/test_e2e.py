import pytest
from backend.app.crud.user import user as crud_user
from backend.app.schemas.user import UserCreate

class TestE2E:
    def test_user_registration_and_login_flow(self, client, db):
        registration_data = {
            "email": "newuser@example.com",
            "login": "newuser",
            "password": "password123",
            "confirm_password": "password123"
        }
        
        register_response = client.post("/register", data=registration_data, follow_redirects=False)
        assert register_response.status_code in [200, 303]
        
        login_response = client.post(
            "/login",
            data={
                "login": "newuser",
                "password": "password123"
            },
            follow_redirects=False
        )
        assert login_response.status_code in [200, 303]
        assert "session_id" in login_response.cookies
    
    def test_create_post_flow(self, client, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        login_response = client.post(
            "/login",
            data={"login": "author", "password": "password123"},
            follow_redirects=False
        )
        assert login_response.status_code in [200, 303]
        
        create_post_response = client.post(
            "/posts/create",
            data={
                "title": "My First Post",
                "content": "This is my first blog post!"
            },
            follow_redirects=False
        )
        
        assert create_post_response.status_code in [200, 303]
    
    def test_search_flow(self, client, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        from backend.app.crud.post import post as crud_post
        from backend.app.schemas.post import PostCreate
        
        post_in = PostCreate(
            title="Django Tutorial",
            content="Learn Django framework"
        )
        crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        db.commit()
        
        search_response = client.get("/search?q=Django")
        
        assert search_response.status_code == 200
        assert "Django" in search_response.text
    
    def test_profile_view_flow(self, client, db):
        user_in = UserCreate(
            email="user@example.com",
            login="testuser",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        db.commit()
        
        profile_response = client.get(f"/profile/{user.id}")
        
        assert profile_response.status_code == 200
        assert "testuser" in profile_response.text

