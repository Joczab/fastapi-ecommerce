from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.user import TokenResponse, UserCreate, UserLogin, UserRead

import src.services.auth as auth_service

router = APIRouter(tags=['Auth'])