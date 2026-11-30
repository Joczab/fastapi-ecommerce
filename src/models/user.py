from sqlalchemy import Column, Integer, String, CheckConstraint, DateTime, func

from src.db.session import Base

class User(Base):
    
    # Nombre de la tabla
    __tablename__ = 'users'

    # Definicion de reglas
    __table_args__ = (
        CheckConstraint("role in ('user', 'admin')", name='ck_users_role'),
    )

    # Columnas
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default='user')
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    