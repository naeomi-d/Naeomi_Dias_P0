from unittest.mock import MagicMock, patch
import pytest

from app.dao.order_dao import OrderDAO


@patch("app.dao.order_dao.get_connection")
def test_create_order_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 101

    dao = OrderDAO()
    order_id = dao.create_order(user_id=1, total_amount=2500.00)

    assert order_id == 101
    mock_cursor.execute.assert_called_once()
    mock_conn.commit.assert_called_once()


@patch("app.dao.order_dao.get_connection")
def test_add_order_item_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    dao = OrderDAO()
    result = dao.add_order_item(
        order_id=101,
        product_id=2,
        quantity=2,
        unit_price=500.00
    )

    assert result is True
    mock_conn.commit.assert_called_once()


@patch("app.dao.order_dao.get_connection")
def test_get_orders_by_user_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        {
            "order_id": 101,
            "user_id": 1,
            "total_amount": 2500.00,
            "status": "PENDING"
        }
    ]

    dao = OrderDAO()
    orders = dao.get_orders_by_user(1)

    assert len(orders) == 1
    assert orders[0]["order_id"] == 101


@patch("app.dao.order_dao.get_connection")
def test_update_order_status_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    dao = OrderDAO()
    result = dao.update_order_status(order_id=101, status="CANCELLED")

    assert result is True


@patch("app.dao.order_dao.get_connection")
def test_add_status_history_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    dao = OrderDAO()
    result = dao.add_status_history(
        order_id=101,
        old_status="PENDING",
        new_status="CANCELLED"
    )

    assert result is True
    mock_conn.commit.assert_called_once()
