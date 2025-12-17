from sqlalchemy.orm import Session
from typing import List
from backend.app.crud.crud_base import CRUDBase
from backend.app.models.models import Comment
from backend.app.schemas.comment import CommentCreate, CommentUpdate

class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):
    def get_by_post(self, db: Session, post_id: int, skip: int = 0, limit: int = 100) -> List[Comment]:
        return db.query(Comment).filter(Comment.post_id == post_id).offset(skip).limit(limit).all()
    
    def get_by_author(self, db: Session, author_id: int, skip: int = 0, limit: int = 100) -> List[Comment]:
        return db.query(Comment).filter(Comment.author_id == author_id).offset(skip).limit(limit).all()

comment = CRUDComment(Comment)