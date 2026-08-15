from unittest.mock import MagicMock, patch
import pytest

from app.dao.cart_dao import CartDAO


@patch("app.dao.cart_dao.get_connection")
def test_get_or_create_cart_existing(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = {
        "cart_id": 1,
        "user_id": 1
    }

    dao = CartDAO()
    cart = dao.get_or_create_cart(1)

    assert cart["cart_id"] == 1
    assert cart["user_id"] == 1


@patch("app.dao.cart_dao.get_connection")
def test_get_cart_items_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        {
            "cart_item_id": 10,
            "cart_id": 1,
            "product_id": 2,
            "quantity": 2,
            "product_name": "Mouse",
            "unit_price": 500.00,
            "subtotal": 1000.00
        }
    ]

    dao = CartDAO()
    items = dao.get_cart_items(1)

    assert len(items) == 1
    assert items[0]["product_name"] == "Mouse"


@patch("app.dao.cart_dao.get_connection")
def test_add_item_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    # Cart exists
    mock_cursor.fetchone.return_value = (1,)

    dao = CartDAO()
    result = dao.add_item(user_id=1, product_id=2, quantity=1)

    assert result is True
    mock_conn.commit.assert_called_once()


@patch("app.dao.cart_dao.get_connection")
def test_update_item_quantity_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    dao = CartDAO()
    result = dao.update_item_quantity(user_id=1, product_id=2, quantity=5)

    assert result is True


@patch("app.dao.cart_dao.get_connection")
def test_remove_item_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    dao = CartDAO()
    result = dao.remove_item(user_id=1, product_id=2)

    assert result is True


@patch("app.dao.cart_dao.get_connection")
def test_clear_cart_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    dao = CartDAO()
    result = dao.clear_cart(user_id=1)

    assert result is True
