from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.user import TokenResponse, UserCreate, UserLogin, UserRead

import src.services.auth as auth_service

router = APIRouter(tags=['Auth'])

@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    return auth_service.register_user(db, user_data)

@router.post('/login', response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    return auth_service.login_user(db, credentials)