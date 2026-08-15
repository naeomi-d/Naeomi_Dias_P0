from unittest.mock import MagicMock, patch
import pytest

from app.dao.user_dao import UserDAO
from app.models.user import Customer, Admin


@patch("app.dao.user_dao.get_connection")
def test_create_user_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 42

    user = Customer(
        user_id=None,
        name="John Doe",
        email="john@example.com",
        password_hash="hashed_pw",
        role="CUSTOMER"
    )

    dao = UserDAO()
    user_id = dao.create_user(user)

    assert user_id == 42
    mock_cursor.execute.assert_called_once()
    mock_conn.commit.assert_called_once()
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()


@patch("app.dao.user_dao.get_connection")
def test_create_user_db_failure(mock_get_connection):
    mock_get_connection.return_value = None

    user = Customer(
        user_id=None,
        name="John Doe",
        email="john@example.com",
        password_hash="hashed_pw",
        role="CUSTOMER"
    )

    dao = UserDAO()
    user_id = dao.create_user(user)

    assert user_id is None


@patch("app.dao.user_dao.get_connection")
def test_get_user_by_email_found(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = {
        "user_id": 1,
        "name": "Admin User",
        "email": "admin@example.com",
        "password_hash": "hash123",
        "role": "ADMIN",
        "is_active": True
    }

    dao = UserDAO()
    user = dao.get_user_by_email("admin@example.com")

    assert user is not None
    assert user["email"] == "admin@example.com"
    assert user["role"] == "ADMIN"
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()


@patch("app.dao.user_dao.get_connection")
def test_get_user_by_email_not_found(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = None

    dao = UserDAO()
    user = dao.get_user_by_email("nonexistent@example.com")

    assert user is None
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()
