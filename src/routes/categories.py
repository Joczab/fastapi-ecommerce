import logging
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session 

import src.repositories.category as categories_repo
from src.db.session import get_db
from src.schemas.category import CategoryCreate, CategoryUpdate, CategoryRead
from src.middlewares.auth import require_admin


logger = logging.getLogger('uvicorn.error')
logger.setLevel(logging.DEBUG)

router = APIRouter(tags=['Categories'])


@router.get('/categories',)
def get_categories(db: Session = Depends(get_db)) -> list[CategoryRead]:
    return categories_repo.get_all(db)


@router.get('/categories/{category_id}')
def get_category(category_id: int, db: Session = Depends(get_db)) -> CategoryRead:
    category = categories_repo.get_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoria no existe'
        )
    return category


@router.post('/categories', status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_category(category: CategoryCreate, db: Session = Depends(get_db)) -> CategoryRead:
    if categories_repo.get_by_name(db, category.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El nombre de la categoria ya existe'
        )   
    return categories_repo.create(db, category.model_dump())


@router.put('/categories/{category_id}', dependencies=[Depends(require_admin)])
def update_category(category_id: int, category: CategoryUpdate, db: Session = Depends(get_db)) -> CategoryRead:
    # Revisar siel id de categoria existe
    current = categories_repo.get_by_id(db, category_id) 
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoria a actualizar no existe'
        )
    # Pasar de pydantic a dict
    changes = category.model_dump(exclude_unset=True)

    # Validar que el nombre de categoria venga en el request
    if 'name' in changes and changes['name'] is None:
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='El nombre no puede estar vacio'
                )
    
    # Validar que el nuevo nombre no exista
    if 'name' in changes:
        existing = categories_repo.get_by_name(db, changes['name'])
        if existing and existing.id != category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Ya existe una categoria con ese nombre'
            )
        
    return categories_repo.update(db, current, changes)


@router.delete('/categories/{category_id}', dependencies=[Depends(require_admin)])
def delete_category(category_id: int, db: Session = Depends(get_db)) -> dict:
    # Verificar que exista la categoria
    category = categories_repo.get_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoria no existe'
        )
    
    try:
        # Verificar que no existan productos asociados a la categoria
        categories_repo.delete(db, category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='No se puede eliminar la categoria porque tiene productos asociados'
        )

    # Retornar mensaje de existo
    return {'message': 'Categoria eliminada'}
