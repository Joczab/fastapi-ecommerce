from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User


def get_by_id(db: Session, user_id: int) -> Optional[User]:
    """Obtener usuario por id"""

    # SELECT * FROM users WHERE id = @id
    return db.get(User, user_id)


def get_by_email(db: Session, email: str) -> Optional[User]:
    """Obtener usuario por email"""

    # SELECT * FROM users WHERE email = @email
    return db.scalar(select(User).where(User.email == email))


def create(db: Session, data: dict) -> User:
    """Crear nuevo usuario"""
    # INSERT INTO (username, email, password) VALUES ('nombre de usuario', 'correo', 'contraseña')

    user = User(**data)

    # Equivalente a insert
    db.add(user)

    # Confirmacion de registro en base de datos
    db.commit()

    # Refresca el objeto user con los datos de la base de datos, incluyendo el id generado
    db.refresh(user)

    # Retorna usuario creado
    return user
