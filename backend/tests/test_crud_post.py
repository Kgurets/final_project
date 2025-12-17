import pytest
from backend.app.crud.post import post as crud_post
from backend.app.crud.user import user as crud_user
from backend.app.schemas.post import PostCreate, PostUpdate
from backend.app.schemas.user import UserCreate

class TestCRUDPost:
    @pytest.fixture
    def test_user(self, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        return crud_user.create(db, obj_in=user_in)
    
    def test_create_post(self, db, test_user, test_post_data):
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(
            db, obj_in=post_in, author_id=test_user.id
        )
        
        assert post.id is not None
        assert post.title == test_post_data["title"]
        assert post.content == test_post_data["content"]
        assert post.author_id == test_user.id
    
    def test_get_post(self, db, test_user, test_post_data):
        post_in = PostCreate(**test_post_data)
        created_post = crud_post.create_with_author(
            db, obj_in=post_in, author_id=test_user.id
        )
        
        retrieved_post = crud_post.get(db, created_post.id)
        
        assert retrieved_post is not None
        assert retrieved_post.id == created_post.id
        assert retrieved_post.title == test_post_data["title"]
    
    def test_get_post_with_author(self, db, test_user, test_post_data):
        post_in = PostCreate(**test_post_data)
        created_post = crud_post.create_with_author(
            db, obj_in=post_in, author_id=test_user.id
        )
        
        retrieved_post = crud_post.get_with_author(db, post_id=created_post.id)
        
        assert retrieved_post is not None
        assert retrieved_post.author is not None
        assert retrieved_post.author.id == test_user.id
    
    def test_update_post(self, db, test_user, test_post_data):
        post_in = PostCreate(**test_post_data)
        created_post = crud_post.create_with_author(
            db, obj_in=post_in, author_id=test_user.id
        )
        
        update_data = PostUpdate(title="Updated Title", content="Updated content")
        updated_post = crud_post.update(db, db_obj=created_post, obj_in=update_data)
        
        assert updated_post.title == "Updated Title"
        assert updated_post.content == "Updated content"
    
    def test_remove_post(self, db, test_user, test_post_data):
        post_in = PostCreate(**test_post_data)
        created_post = crud_post.create_with_author(
            db, obj_in=post_in, author_id=test_user.id
        )
        post_id = created_post.id
        
        removed_post = crud_post.remove(db, id=post_id)
        
        assert removed_post is not None
        assert removed_post.id == post_id
        
        retrieved_post = crud_post.get(db, post_id)
        assert retrieved_post is None
    
    def test_search_fulltext(self, db, test_user):
        posts_data = [
            {"title": "Python tutorial", "content": "Learn Python programming"},
            {"title": "Django guide", "content": "Build web apps with Django"},
            {"title": "FastAPI tutorial", "content": "Fast API development"}
        ]
        
        for post_data in posts_data:
            post_in = PostCreate(**post_data)
            crud_post.create_with_author(db, obj_in=post_in, author_id=test_user.id)
        
        results = crud_post.search_fulltext(db, "Python", limit=10)
        
        assert len(results) > 0
        assert any("Python" in post.title for score, post in results)

