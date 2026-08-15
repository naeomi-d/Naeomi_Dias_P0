from unittest.mock import MagicMock, patch
import pytest

from app.services.order_service import OrderService
from app.models.product import Product
from app.exceptions.order_exceptions import (
    OrderValidationError,
    OrderNotFoundError,
    InvalidOrderStatusError
)
from app.exceptions.cart_exceptions import EmptyCartError, InsufficientStockError


# ============================================================
# PLACE ORDER
# ============================================================

@patch("app.services.order_service.get_connection")
@patch("app.services.order_service.ProductDAO")
@patch("app.services.order_service.CartDAO")
@patch("app.services.order_service.OrderDAO")
def test_place_order_success(
    mock_order_dao_class,
    mock_cart_dao_class,
    mock_product_dao_class,
    mock_get_conn
):
    mock_conn = MagicMock()
    mock_get_conn.return_value = mock_conn

    mock_order_dao = mock_order_dao_class.return_value
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_cart_dao.get_cart_items.return_value = [
        {"product_id": 1, "quantity": 2, "unit_price": 500.0, "subtotal": 1000.0}
    ]

    mock_product = Product(
        product_id=1,
        product_name="Mouse",
        category_id=1,
        description="Wireless mouse",
        price=500.0,
        stock_quantity=10
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    mock_order_dao.create_order.return_value = 101
    mock_order_dao.add_order_item.return_value = True
    mock_product_dao.update_stock.return_value = True
    mock_order_dao.add_status_history.return_value = True
    mock_cart_dao.clear_cart.return_value = True

    service = OrderService()
    order_id = service.place_order(user_id=1)

    assert order_id == 101
    mock_conn.commit.assert_called_once()
    mock_conn.close.assert_called_once()


@patch("app.services.order_service.CartDAO")
def test_place_order_empty_cart(mock_cart_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_cart_dao.get_cart_items.return_value = []

    service = OrderService()
    with pytest.raises(EmptyCartError, match="Cannot place order because cart is empty"):
        service.place_order(user_id=1)


@patch("app.services.order_service.ProductDAO")
@patch("app.services.order_service.CartDAO")
def test_place_order_insufficient_stock(mock_cart_dao_class, mock_product_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_cart_dao.get_cart_items.return_value = [
        {"product_id": 1, "quantity": 5}
    ]
    mock_product = Product(
        product_id=1,
        product_name="Laptop",
        category_id=1,
        description="Laptop",
        price=50000.0,
        stock_quantity=2
    )
    mock_product_dao.get_product_by_id.return_value = mock_product

    service = OrderService()
    with pytest.raises(InsufficientStockError, match="Insufficient stock for Laptop"):
        service.place_order(user_id=1)


@patch("app.services.order_service.get_connection")
@patch("app.services.order_service.ProductDAO")
@patch("app.services.order_service.CartDAO")
@patch("app.services.order_service.OrderDAO")
def test_place_order_rollback_on_failure(
    mock_order_dao_class,
    mock_cart_dao_class,
    mock_product_dao_class,
    mock_get_conn
):
    mock_conn = MagicMock()
    mock_get_conn.return_value = mock_conn

    mock_order_dao = mock_order_dao_class.return_value
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_cart_dao.get_cart_items.return_value = [
        {"product_id": 1, "quantity": 2}
    ]
    mock_product = Product(
        product_id=1,
        product_name="Mouse",
        category_id=1,
        description="Mouse",
        price=500.0,
        stock_quantity=10
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    # Simulate DB error during create_order
    mock_order_dao.create_order.return_value = None

    service = OrderService()
    with pytest.raises(OrderValidationError, match="Order could not be created"):
        service.place_order(user_id=1)

    mock_conn.rollback.assert_called_once()
    mock_conn.close.assert_called_once()


# ============================================================
# CANCEL ORDER
# ============================================================

@patch("app.services.order_service.get_connection")
@patch("app.services.order_service.ProductDAO")
@patch("app.services.order_service.OrderDAO")
def test_cancel_order_success(
    mock_order_dao_class,
    mock_product_dao_class,
    mock_get_conn
):
    mock_conn = MagicMock()
    mock_get_conn.return_value = mock_conn

    mock_order_dao = mock_order_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_order_dao.get_order_by_id.return_value = {
        "order_id": 101,
        "user_id": 1,
        "status": "PENDING"
    }
    mock_order_dao.get_order_items.return_value = [
        {"product_id": 1, "quantity": 2, "product_name": "Mouse"}
    ]
    mock_product_dao.restore_stock.return_value = True
    mock_order_dao.update_order_status.return_value = True
    mock_order_dao.add_status_history.return_value = True

    service = OrderService()
    result = service.cancel_order(user_id=1, order_id=101)

    assert result is True
    mock_product_dao.restore_stock.assert_called_once_with(1, 2, connection=mock_conn)
    mock_order_dao.update_order_status.assert_called_once_with(101, "CANCELLED", connection=mock_conn)
    mock_conn.commit.assert_called_once()
    mock_conn.close.assert_called_once()


@patch("app.services.order_service.OrderDAO")
def test_cancel_order_not_found(mock_order_dao_class):
    mock_order_dao = mock_order_dao_class.return_value
    mock_order_dao.get_order_by_id.return_value = None

    service = OrderService()
    with pytest.raises(OrderNotFoundError, match="Order not found"):
        service.cancel_order(user_id=1, order_id=999)


@patch("app.services.order_service.OrderDAO")
def test_cancel_order_already_cancelled(mock_order_dao_class):
    mock_order_dao = mock_order_dao_class.return_value
    mock_order_dao.get_order_by_id.return_value = {
        "order_id": 101,
        "user_id": 1,
        "status": "CANCELLED"
    }

    service = OrderService()
    with pytest.raises(InvalidOrderStatusError, match="Only pending orders can be cancelled"):
        service.cancel_order(user_id=1, order_id=101)
