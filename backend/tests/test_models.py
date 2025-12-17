import pytest
from backend.app.models.user import User
from backend.app.models.post import Post
from backend.app.models.comment import Comment
from backend.app.models.category import Category
from backend.app.models.favorite import Favorite
from backend.app.models.rating import Rating

class TestModels:
    def test_user_model(self, db):
        user = User(
            email="test@example.com",
            login="testuser",
            hashed_password="hash123",
            role="user"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.login == "testuser"
        assert user.role == "user"
        assert user.is_active is True
    
    def test_post_model(self, db):
        user = User(
            email="author@example.com",
            login="author",
            hashed_password="hash123"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        post = Post(
            title="Test Post",
            content="Test content",
            author_id=user.id
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        
        assert post.id is not None
        assert post.title == "Test Post"
        assert post.content == "Test content"
        assert post.author_id == user.id
    
    def test_comment_model(self, db):
        user = User(
            email="user@example.com",
            login="user",
            hashed_password="hash123"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        post = Post(
            title="Post",
            content="Content",
            author_id=user.id
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        
        comment = Comment(
            content="Test comment",
            post_id=post.id,
            user_id=user.id
        )
        db.add(comment)
        db.commit()
        db.refresh(comment)
        
        assert comment.id is not None
        assert comment.content == "Test comment"
        assert comment.post_id == post.id
        assert comment.user_id == user.id
    
    def test_category_model(self, db):
        category = Category(
            name="Technology",
            description="Tech posts"
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        
        assert category.id is not None
        assert category.name == "Technology"
        assert category.description == "Tech posts"
    
    def test_favorite_model(self, db):
        user = User(
            email="user@example.com",
            login="user",
            hashed_password="hash123"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        post = Post(
            title="Post",
            content="Content",
            author_id=user.id
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        
        favorite = Favorite(
            user_id=user.id,
            post_id=post.id
        )
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        
        assert favorite.id is not None
        assert favorite.user_id == user.id
        assert favorite.post_id == post.id
    
    def test_rating_model(self, db):
        user = User(
            email="user@example.com",
            login="user",
            hashed_password="hash123"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        post = Post(
            title="Post",
            content="Content",
            author_id=user.id
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        
        rating = Rating(
            user_id=user.id,
            post_id=post.id,
            value=5
        )
        db.add(rating)
        db.commit()
        db.refresh(rating)
        
        assert rating.id is not None
        assert rating.user_id == user.id
        assert rating.post_id == post.id
        assert rating.value == 5

