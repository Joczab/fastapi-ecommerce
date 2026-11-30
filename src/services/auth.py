from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.core.config import settings
from src.models.user import User
from src.schemas.user import UserCreate, UserLogin, TokenResponse
import src.repositories.user as user_repository

def register_user(db: Session, user_data: UserCreate) -> User:
    
    if user_repository.get_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El correo electrónico ya está registrado.",
        )
    
    hashed_password = bcrypt.hashpw(user_data.password.encode('utf-8'),bcrypt.gensalt(),).decode('utf-8')
        
    return user_repository.create(db, {'email': user_data.email, 'hashed_password': hashed_password, 'role': 'user'}) 

def login_user(db: Session, credentials: UserLogin) -> TokenResponse:
    
    user = user_repository.get_by_email(db, credentials.email)
    
    if not user or not bcrypt.checkpw(credentials.password.encode('utf-8'), user.hashed_password.encode('utf-8')):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Credenciales invalidas')

    payload = {'sub': str(user.id), 'role': user.role, 'exp': datetime.now(tz=timezone.utc) + timedelta(hours=2)}
    token = jwt.encode(payload, settings.jwt_secret, algorithm='HS256')
    
    return TokenResponse(access_token=token, token_type='bearer')