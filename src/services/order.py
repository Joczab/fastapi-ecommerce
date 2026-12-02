from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from src.models.order import Order
from src.schemas.order import OrderCreate
import src.repositories.order as order_repository
import src.repositories.product as product_repository


def create_order(db: Session, user_id: int, order_data: OrderCreate) -> Order:

    product_ids = [item.product_id for item in order_data.items]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hay productos duplicados en la orden.",
        )

    total_amount = Decimal("0.00")
    prepared_items = []

    for item in order_data.items:
        product = product_repository.get_by_id(db, item.product_id)
        if not product:
            http_exception = HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto con ID {item.product_id} no encontrado.",
            )
            raise http_exception
        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Producto con ID {item.product_id} no está activo.",
            )
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{product.name} no tiene suficiente stock. Stock disponible: {product.stock}, cantidad solicitada: {item.quantity}.",
            )
            
        total_amount += product.price * item.quantity
        prepared_items.append((product, item.quantity, product.price))

    try:
        order = order_repository.create(db, user_id=user_id, total_amount=total_amount)
        for product, quantity, unit_price in prepared_items:
            product.stock -= quantity
            order_repository.create_item(db, order_id=order.id, product_id=product.id, quantity=quantity, unit_price=unit_price)
        db.commit()
        db.refresh(order)                
        return order
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al crear la orden.",
        )

def list_orders(db: Session, current_user: dict[str, Any]) -> list[Order]:
    if current_user['role'] == 'admin':
        return order_repository.get_all(db)
    else:
        return order_repository.get_by_user_id(db, current_user['id'])

def get_order(db: Session, order_id: int, current_user: dict[str, Any]) -> Order:
    order = order_repository.get_by_id(db, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden con ID {order_id} no encontrada.",
        )
    if current_user['role'] != 'admin' and order.user_id != current_user['id']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para acceder a esta orden.",
        )
    return order