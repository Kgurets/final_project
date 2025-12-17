from typing import List, Optional, Tuple

from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from backend.app.crud.crud_base import CRUDBase
from backend.app.models.post import Post
from backend.app.schemas.post import PostCreate, PostUpdate


class CRUDPost(CRUDBase[Post, PostCreate, PostUpdate]):
    def get_with_author(self, db: Session, post_id: int) -> Optional[Post]:
        return (
            db.query(Post)
            .filter(Post.id == post_id)
            .join(Post.author)
            .first()
        )
    
    def create_with_author(self, db: Session, *, obj_in: PostCreate, author_id: int) -> Post:
        obj_data = obj_in.model_dump(exclude_unset=True) if hasattr(obj_in, 'model_dump') else obj_in.dict()
        db_obj = Post(**obj_data, author_id=author_id)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def search_fulltext(self, db: Session, query: str, limit: int = 100) -> List[Tuple[int, Post]]:
        """
        Full-text search with relevance scoring.
        Returns list of tuples (relevance_score, post) sorted by score descending.
        """
        if not query or not query.strip():
            return []
        
        search_terms = query.strip().lower().split()
        
        conditions = []
        for term in search_terms:
            term_pattern = f"%{term}%"
            conditions.append(
                or_(
                    Post.title.ilike(term_pattern),
                    Post.content.ilike(term_pattern)
                )
            )
        
        combined_condition = and_(*conditions) if len(conditions) > 1 else conditions[0]
        
        posts = db.query(Post).filter(combined_condition).limit(limit * 2).all()
        
        posts_with_scores = []
        for post in posts:
            score = 0
            title_lower = post.title.lower()
            content_lower = post.content.lower()
            
            for term in search_terms:
                if term in title_lower:
                    score += 10
                    if title_lower.startswith(term):
                        score += 5
                    if title_lower == term:
                        score += 10
                if term in content_lower:
                    score += 1
                    if content_lower.startswith(term):
                        score += 2
            
            posts_with_scores.append((score, post))
        
        posts_with_scores.sort(key=lambda x: x[0], reverse=True)
        return posts_with_scores[:limit]


post = CRUDPost(Post)

