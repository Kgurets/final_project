import pytest
from backend.app.crud.user import user as crud_user
from backend.app.crud.post import post as crud_post
from backend.app.schemas.user import UserCreate
from backend.app.schemas.post import PostCreate

class TestAPIPosts:
    @pytest.fixture
    def authenticated_client(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        login_response = client.post(
            "/login",
            data={
                "login": test_user_data["login"],
                "password": test_user_data["password"]
            }
        )
        
        return client
    
    def test_create_post_page_requires_auth(self, client):
        response = client.get("/posts/create", follow_redirects=False)
        
        assert response.status_code in [303, 401]
    
    def test_create_post_requires_auth(self, client):
        response = client.post(
            "/posts/create",
            data={"title": "Test", "content": "Content"},
            follow_redirects=False
        )
        
        assert response.status_code in [303, 401]
    
    def test_create_post_authenticated(self, authenticated_client, db, test_user_data):
        user = crud_user.get_by_login(db, login=test_user_data["login"])
        
        response = authenticated_client.post(
            "/posts/create",
            data={
                "title": "Test Post",
                "content": "This is test content"
            },
            follow_redirects=False
        )
        
        assert response.status_code in [303, 200]
    
    def test_view_post(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(title="Test Post", content="Test content")
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        response = client.get(f"/posts/{post.id}")
        
        assert response.status_code == 200
        assert "Test Post" in response.text
    
    def test_search_posts(self, client, db, test_user_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(title="Python Tutorial", content="Learn Python")
        crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        response = client.get("/search?q=Python")
        
        assert response.status_code == 200
        assert "Python" in response.text

