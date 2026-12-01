from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.order import Order
from src.models.order_item import OrderItem

def get_all(db: Session) -> list[Order]:
    return list(db.scalars(select(Order).order_by(Order.id)))


def get_by_user_id(db: Session, user_id: int) -> list[Order]:
    return list(
        db.scalars(select(Order).where(Order.user_id == user_id).order_by(Order.id))
    )


def get_by_id(db: Session, order_id: int) -> Optional[Order]:
    return db.get(Order, order_id)


def create(db: Session, user_id: int, total_amount: Decimal) -> Order:
    order = Order(user_id=user_id, status="pending", total_amount=total_amount)
    db.add(order)
    db.flush()
    return order


def create_item(
    db: Session, order_id: int, product_id: int, quantity: int, unit_price: Decimal
) -> OrderItem:
    order_item = OrderItem(
        order_id=order_id,
        product_id=product_id,
        quantity=quantity,
        unit_price=unit_price,
    )
    db.add(order_item)
    return order_item
