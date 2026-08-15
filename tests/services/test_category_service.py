from unittest.mock import MagicMock, patch
import pytest

from app.services.category_service import CategoryService
from app.models.category import Category
from app.exceptions.category_exceptions import CategoryValidationError


# ============================================================
# ADD CATEGORY
# ============================================================

@patch("app.services.category_service.CategoryDAO")
def test_add_category_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_all_categories.return_value = []
    mock_dao.add_category.return_value = 1

    service = CategoryService()
    category = Category(category_name="Books", description="Novels and textbooks")
    cat_id = service.add_category(category)

    assert cat_id == 1
    mock_dao.add_category.assert_called_once()


@patch("app.services.category_service.CategoryDAO")
def test_add_category_empty_name(mock_dao_class):
    service = CategoryService()
    category = Category(category_name="   ", description="Empty")

    with pytest.raises(CategoryValidationError, match="Category name cannot be empty"):
        service.add_category(category)


@patch("app.services.category_service.CategoryDAO")
def test_add_category_duplicate_name(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_all_categories.return_value = [
        {"category_id": 1, "category_name": "Books"}
    ]

    service = CategoryService()
    category = Category(category_name="books", description="Duplicate")

    with pytest.raises(CategoryValidationError, match="A category with this name already exists"):
        service.add_category(category)


# ============================================================
# GET & UPDATE CATEGORY
# ============================================================

@patch("app.services.category_service.CategoryDAO")
def test_get_category_by_id_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_category_by_id.return_value = {
        "category_id": 1,
        "category_name": "Electronics"
    }

    service = CategoryService()
    cat = service.get_category_by_id(1)

    assert cat["category_name"] == "Electronics"


@patch("app.services.category_service.CategoryDAO")
def test_get_category_by_id_invalid_id(mock_dao_class):
    service = CategoryService()
    with pytest.raises(CategoryValidationError, match="Invalid category ID"):
        service.get_category_by_id(0)


@patch("app.services.category_service.CategoryDAO")
def test_deactivate_category_already_inactive(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_category_by_id_any_status.return_value = {
        "category_id": 1,
        "category_name": "Old Cat",
        "is_active": False
    }

    service = CategoryService()
    with pytest.raises(CategoryValidationError, match="Category is already inactive"):
        service.deactivate_category(1)


@patch("app.services.category_service.CategoryDAO")
def test_reactivate_category_already_active(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.get_category_by_id_any_status.return_value = {
        "category_id": 1,
        "category_name": "Active Cat",
        "is_active": True
    }

    service = CategoryService()
    with pytest.raises(CategoryValidationError, match="Category is already active"):
        service.reactivate_category(1)
