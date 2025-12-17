from sqlalchemy.orm import Session
from typing import Optional
from backend.app.crud.crud_base import CRUDBase
from backend.app.models.models import Category
from backend.app.schemas.category import CategoryCreate, CategoryUpdate

class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    def get_by_name(self, db: Session, name: str) -> Optional[Category]:
        return db.query(Category).filter(Category.name == name).first()

category = CRUDCategory(Category)