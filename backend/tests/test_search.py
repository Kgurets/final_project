import pytest
from backend.app.crud.post import post as crud_post
from backend.app.crud.user import user as crud_user
from backend.app.schemas.post import PostCreate
from backend.app.schemas.user import UserCreate

class TestSearch:
    def test_search_fulltext_finds_by_title(self, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Python Tutorial",
            content="Learn Python programming"
        )
        crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        results = crud_post.search_fulltext(db, "Python", limit=10)
        
        assert len(results) > 0
        assert any("Python" in post.title for _, post in results)
    
    def test_search_fulltext_finds_by_content(self, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Random Title",
            content="This post is about Django framework"
        )
        crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        results = crud_post.search_fulltext(db, "Django", limit=10)
        
        assert len(results) > 0
        assert any("Django" in post.content for _, post in results)
    
    def test_search_fulltext_relevance_scoring(self, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post1_in = PostCreate(
            title="Django Tutorial",
            content="Learn Django"
        )
        post2_in = PostCreate(
            title="Random Title",
            content="This is about Django framework"
        )
        crud_post.create_with_author(db, obj_in=post1_in, author_id=user.id)
        crud_post.create_with_author(db, obj_in=post2_in, author_id=user.id)
        
        results = crud_post.search_fulltext(db, "Django", limit=10)
        
        assert len(results) >= 2
        scores = [score for score, _ in results]
        assert scores[0] >= scores[1]
    
    def test_search_fulltext_empty_query(self, db):
        results = crud_post.search_fulltext(db, "", limit=10)
        
        assert len(results) == 0
    
    def test_search_fulltext_case_insensitive(self, db):
        user_in = UserCreate(
            email="author@example.com",
            login="author",
            password="password123"
        )
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(
            title="Python Programming",
            content="Learn Python"
        )
        crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        results_lower = crud_post.search_fulltext(db, "python", limit=10)
        results_upper = crud_post.search_fulltext(db, "PYTHON", limit=10)
        
        assert len(results_lower) > 0
        assert len(results_upper) > 0

