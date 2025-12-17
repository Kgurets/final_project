from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.category import CategoryCreate, CategoryUpdate, CategoryInDB
from backend.app.crud.category import category as crud_category

router = APIRouter()

@router.post("/", response_model=CategoryInDB)
def create_category(
    *,
    db: Session = Depends(get_db),
    category_in: CategoryCreate,
):
    """Создать категорию"""
    existing_category = crud_category.get_by_name(db, name=category_in.name)
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists"
        )
    
    category = crud_category.create(db, obj_in=category_in)
    return category

@router.get("/", response_model=List[CategoryInDB])
def read_categories(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """Получить список категорий"""
    categories = crud_category.get_multi(db, skip=skip, limit=limit)
    return categories

@router.get("/{category_id}", response_model=CategoryInDB)
def read_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    """Получить категорию по ID"""
    category = crud_category.get(db, id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category

@router.delete("/{category_id}", response_model=dict)
def delete_category(
    *,
    db: Session = Depends(get_db),
    category_id: int,
):
    """Удалить категорию"""
    category = crud_category.get(db, id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    crud_category.remove(db, id=category_id)
    return {"message": "Category deleted successfully"}