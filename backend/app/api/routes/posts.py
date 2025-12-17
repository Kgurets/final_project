from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_active_user
from backend.app.schemas.post import PostCreate, PostUpdate, PostPublic
from backend.app.crud.post import post as crud_post
from backend.app.models.models import User

router = APIRouter()

@router.post("/", response_model=PostPublic)
def create_post(
    *,
    db: Session = Depends(get_db),
    post_in: PostCreate,
    current_user: User = Depends(get_current_active_user),
):
    """Создать новый пост"""
    post = crud_post.create_with_author(
        db, obj_in=post_in, author_id=current_user.id
    )
    return post

@router.get("/", response_model=List[PostPublic])
def read_posts(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    """Получить список постов с пагинацией"""
    posts = crud_post.get_multi(db, skip=skip, limit=limit)
    return posts

@router.get("/{post_id}", response_model=PostPublic)
def read_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    """Получить пост по ID"""
    post = crud_post.get(db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    return post

@router.put("/{post_id}", response_model=PostPublic)
def update_post(
    *,
    db: Session = Depends(get_db),
    post_id: int,
    post_in: PostUpdate,
    current_user: User = Depends(get_current_active_user),
):
    """Обновить пост"""
    post = crud_post.get(db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    # Проверяем, что пользователь - автор поста
    if post.author_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    post = crud_post.update(db, db_obj=post, obj_in=post_in)
    return post

@router.delete("/{post_id}", response_model=dict)
def delete_post(
    *,
    db: Session = Depends(get_db),
    post_id: int,
    current_user: User = Depends(get_current_active_user),
):
    """Удалить пост"""
    post = crud_post.get(db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    if post.author_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    crud_post.remove(db, id=post_id)
    return {"message": "Post deleted successfully"}