from unittest.mock import MagicMock, patch
import pytest

from app.dao.category_dao import CategoryDAO
from app.models.category import Category


@patch("app.dao.category_dao.get_connection")
def test_add_category_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.lastrowid = 5

    category = Category(
        category_name="Electronics",
        description="Gadgets and appliances"
    )

    dao = CategoryDAO()
    category_id = dao.add_category(category)

    assert category_id == 5
    mock_cursor.execute.assert_called_once()
    mock_conn.commit.assert_called_once()


@patch("app.dao.category_dao.get_connection")
def test_get_all_categories_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        {"category_id": 1, "category_name": "Electronics", "is_active": True},
        {"category_id": 2, "category_name": "Clothing", "is_active": True}
    ]

    dao = CategoryDAO()
    categories = dao.get_all_categories()

    assert len(categories) == 2
    assert categories[0]["category_name"] == "Electronics"


@patch("app.dao.category_dao.get_connection")
def test_get_category_by_id_found(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = {
        "category_id": 1,
        "category_name": "Electronics",
        "is_active": True
    }

    dao = CategoryDAO()
    category = dao.get_category_by_id(1)

    assert category is not None
    assert category["category_name"] == "Electronics"


@patch("app.dao.category_dao.get_connection")
def test_update_category_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    category = Category(
        category_id=1,
        category_name="Home & Electronics",
        description="Updated"
    )

    dao = CategoryDAO()
    result = dao.update_category(category)

    assert result is True


@patch("app.dao.category_dao.get_connection")
def test_deactivate_category_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    dao = CategoryDAO()
    result = dao.deactivate_category(1)

    assert result is True


@patch("app.dao.category_dao.get_connection")
def test_reactivate_category_success(mock_get_connection):
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_get_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.rowcount = 1

    dao = CategoryDAO()
    result = dao.reactivate_category(1)

    assert result is True
