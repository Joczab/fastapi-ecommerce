from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
import src.repositories.category as categories_repo
import src.repositories.product as products_repo
from src.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(tags=['Products'])


@router.get('/products', response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    data = products_repo.get_all(db)
    if not data:
        return []
    return data


@router.post('/products', response_model=ProductRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_product(product: ProductCreate, db: Session=Depends(get_db)) -> ProductRead:
    if not categories_repo.get_by_id(db, product.category_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoria no existe'
        )
    return products_repo.create(db, product.model_dump())


@router.put('/products/{product_id}', response_model=ProductRead, dependencies=[Depends(require_admin)])
def update_product(product_id: int, product: ProductUpdate, db: Session=Depends(get_db)) -> ProductRead:
    current = products_repo.get_by_id(db,product_id)
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Producto no encontrado'
        )
    changes = product.model_dump(exclude_unset=True, exclude_none=True)
    return products_repo.update(db, current, changes)


@router.delete('/products/{product_id}', dependencies=[Depends(require_admin)])
def delete_product(product_id: int, db: Session=Depends(get_db)):
    current = products_repo.get_by_id(db, product_id)
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Producto no encontrado'
        )
        
    products_repo.delete(db, current)
    
    return  {'message': 'Producto eliminado'}

