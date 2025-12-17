import pytest
from backend.app.crud.category import category as crud_category
from backend.app.schemas.category import CategoryCreate

class TestCRUDCategory:
    def test_create_category(self, db):
        category_in = CategoryCreate(name="Technology", description="Tech posts")
        category = crud_category.create(db, obj_in=category_in)
        
        assert category.id is not None
        assert category.name == "Technology"
        assert category.description == "Tech posts"
    
    def test_get_category(self, db):
        category_in = CategoryCreate(name="Science", description="Science posts")
        created_category = crud_category.create(db, obj_in=category_in)
        
        retrieved_category = crud_category.get(db, created_category.id)
        
        assert retrieved_category is not None
        assert retrieved_category.id == created_category.id
        assert retrieved_category.name == "Science"
    
    def test_get_multi_categories(self, db):
        for i in range(3):
            category_in = CategoryCreate(name=f"Category{i}", description=f"Desc{i}")
            crud_category.create(db, obj_in=category_in)
        
        categories = crud_category.get_multi(db, skip=0, limit=10)
        
        assert len(categories) == 3
    
    def test_update_category(self, db):
        category_in = CategoryCreate(name="Old Name", description="Old desc")
        created_category = crud_category.create(db, obj_in=category_in)
        
        from backend.app.schemas.category import CategoryUpdate
        update_data = CategoryUpdate(name="New Name", description="New desc")
        updated_category = crud_category.update(db, db_obj=created_category, obj_in=update_data)
        
        assert updated_category.name == "New Name"
        assert updated_category.description == "New desc"
    
    def test_remove_category(self, db):
        category_in = CategoryCreate(name="To Delete", description="Will be deleted")
        created_category = crud_category.create(db, obj_in=category_in)
        category_id = created_category.id
        
        removed_category = crud_category.remove(db, id=category_id)
        
        assert removed_category is not None
        assert removed_category.id == category_id
        
        retrieved_category = crud_category.get(db, category_id)
        assert retrieved_category is None

