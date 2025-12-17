from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_active_user
from backend.app.schemas.comment import CommentCreate, CommentUpdate, CommentPublic
from backend.app.crud.comment import comment as crud_comment
from backend.app.models.models import User

router = APIRouter()

@router.post("/", response_model=CommentPublic)
def create_comment(
    *,
    db: Session = Depends(get_db),
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_active_user),
):
    """Создать комментарий"""
    comment = crud_comment.create_with_author(
        db, obj_in=comment_in, author_id=current_user.id
    )
    return comment

@router.get("/", response_model=List[CommentPublic])
def read_comments(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Получить список комментариев"""
    comments = crud_comment.get_multi(db, skip=skip, limit=limit)
    return comments

@router.get("/{comment_id}", response_model=CommentPublic)
def read_comment(
    comment_id: int,
    db: Session = Depends(get_db),
):
    """Получить комментарий по ID"""
    comment = crud_comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    return comment

@router.put("/{comment_id}", response_model=CommentPublic)
def update_comment(
    *,
    db: Session = Depends(get_db),
    comment_id: int,
    comment_in: CommentUpdate,
    current_user: User = Depends(get_current_active_user),
):
    """Обновить комментарий"""
    comment = crud_comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    if comment.author_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    comment = crud_comment.update(db, db_obj=comment, obj_in=comment_in)
    return comment

@router.delete("/{comment_id}", response_model=dict)
def delete_comment(
    *,
    db: Session = Depends(get_db),
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
):
    """Удалить комментарий"""
    comment = crud_comment.get(db, id=comment_id)
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found"
        )
    
    if comment.author_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    crud_comment.remove(db, id=comment_id)
    return {"message": "Comment deleted successfully"}