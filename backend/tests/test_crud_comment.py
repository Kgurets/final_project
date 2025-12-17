import pytest
from backend.app.crud.comment import comment as crud_comment
from backend.app.crud.user import user as crud_user
from backend.app.crud.post import post as crud_post
from backend.app.schemas.comment import CommentCreate
from backend.app.schemas.user import UserCreate
from backend.app.schemas.post import PostCreate

class TestCRUDComment:
    def test_create_comment(self, db, test_user_data, test_post_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        comment_in = CommentCreate(content="Great post!", post_id=post.id, user_id=user.id)
        comment = crud_comment.create(db, obj_in=comment_in)
        
        assert comment.id is not None
        assert comment.content == "Great post!"
        assert comment.post_id == post.id
        assert comment.user_id == user.id
    
    def test_get_comment(self, db, test_user_data, test_post_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        comment_in = CommentCreate(content="Test comment", post_id=post.id, user_id=user.id)
        created_comment = crud_comment.create(db, obj_in=comment_in)
        
        retrieved_comment = crud_comment.get(db, created_comment.id)
        
        assert retrieved_comment is not None
        assert retrieved_comment.id == created_comment.id
        assert retrieved_comment.content == "Test comment"
    
    def test_get_by_post(self, db, test_user_data, test_post_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        comment1_in = CommentCreate(content="Comment 1", post_id=post.id, user_id=user.id)
        comment2_in = CommentCreate(content="Comment 2", post_id=post.id, user_id=user.id)
        crud_comment.create(db, obj_in=comment1_in)
        crud_comment.create(db, obj_in=comment2_in)
        
        comments = crud_comment.get_by_post(db, post_id=post.id)
        
        assert len(comments) == 2
    
    def test_update_comment(self, db, test_user_data, test_post_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        comment_in = CommentCreate(content="Original", post_id=post.id, user_id=user.id)
        created_comment = crud_comment.create(db, obj_in=comment_in)
        
        from backend.app.schemas.comment import CommentUpdate
        update_data = CommentUpdate(content="Updated comment")
        updated_comment = crud_comment.update(db, db_obj=created_comment, obj_in=update_data)
        
        assert updated_comment.content == "Updated comment"
    
    def test_remove_comment(self, db, test_user_data, test_post_data):
        user_in = UserCreate(**test_user_data)
        user = crud_user.create(db, obj_in=user_in)
        
        post_in = PostCreate(**test_post_data)
        post = crud_post.create_with_author(db, obj_in=post_in, author_id=user.id)
        
        comment_in = CommentCreate(content="To be deleted", post_id=post.id, user_id=user.id)
        created_comment = crud_comment.create(db, obj_in=comment_in)
        comment_id = created_comment.id
        
        removed_comment = crud_comment.remove(db, id=comment_id)
        
        assert removed_comment is not None
        assert removed_comment.id == comment_id
        
        retrieved_comment = crud_comment.get(db, comment_id)
        assert retrieved_comment is None

