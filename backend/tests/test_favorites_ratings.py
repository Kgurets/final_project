import pytest
from backend.app.crud.user import user as crud_user
from backend.app.crud.post import post as crud_post
from backend.app.models.favorite import Favorite
from backend.app.models.rating import Rating
from backend.app.schemas.user import UserCreate
from backend.app.schemas.post import PostCreate

class TestFavoritesRatings:
    def test_create_favorite(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Favorite Post",
            content="This will be favorited"
        )
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        favorite = Favorite(user_id=user.id, post_id=post.id)
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        
        assert favorite.id is not None
        assert favorite.user_id == user.id
        assert favorite.post_id == post.id
    
    def test_create_rating(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Rated Post",
            content="This will be rated"
        )
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        rating = Rating(user_id=user.id, post_id=post.id, value=5)
        db.add(rating)
        db.commit()
        db.refresh(rating)
        
        assert rating.id is not None
        assert rating.user_id == user.id
        assert rating.post_id == post.id
        assert rating.value == 5
    
    def test_favorite_unique_constraint(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Post",
            content="Content"
        )
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        favorite1 = Favorite(user_id=user.id, post_id=post.id)
        db.add(favorite1)
        db.commit()
        
        favorite2 = Favorite(user_id=user.id, post_id=post.id)
        db.add(favorite2)
        
        with pytest.raises(Exception):
            db.commit()
    
    def test_rating_unique_constraint(self, db):
        user_in = UserCreate(
            email="user@example.com",
            login="user",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Post",
            content="Content"
        )
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        rating1 = Rating(user_id=user.id, post_id=post.id, value=3)
        db.add(rating1)
        db.commit()
        
        rating2 = Rating(user_id=user.id, post_id=post.id, value=5)
        db.add(rating2)
        
        with pytest.raises(Exception):
            db.commit()
    
    def test_multiple_users_can_favorite_same_post(self, db):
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
        
        post_in = PostCreate(
            title="Popular Post",
            content="Many favorites"
        )
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user1.id)
        
        favorite1 = Favorite(user_id=user1.id, post_id=post.id)
        favorite2 = Favorite(user_id=user2.id, post_id=post.id)
        db.add(favorite1)
        db.add(favorite2)
        db.commit()
        
        favorites = db.query(Favorite).filter(Favorite.post_id == post.id).all()
        assert len(favorites) == 2

