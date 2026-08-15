from unittest.mock import MagicMock, patch
import pytest

from app.services.cart_service import CartService
from app.models.product import Product
from app.exceptions.cart_exceptions import (
    CartValidationError,
    InsufficientStockError
)


# ============================================================
# GET CART
# ============================================================

@patch("app.services.cart_service.CartDAO")
def test_get_cart_success(mock_cart_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_cart_dao.get_cart_items.return_value = [
        {"product_id": 1, "product_name": "Laptop", "quantity": 1, "subtotal": 75000}
    ]

    service = CartService()
    items = service.get_cart(1)

    assert len(items) == 1
    assert items[0]["product_name"] == "Laptop"
    mock_cart_dao.get_cart_items.assert_called_once_with(1)


@patch("app.services.cart_service.CartDAO")
def test_get_cart_invalid_user_id(mock_cart_dao_class):
    service = CartService()
    with pytest.raises(CartValidationError, match="Invalid user ID"):
        service.get_cart(0)


# ============================================================
# ADD TO CART
# ============================================================

@patch("app.services.cart_service.ProductDAO")
@patch("app.services.cart_service.CartDAO")
def test_add_to_cart_success(mock_cart_dao_class, mock_product_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_product = Product(
        product_id=1,
        product_name="Laptop",
        category_id=1,
        description="Gaming laptop",
        price=75000.0,
        stock_quantity=10
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    mock_cart_dao.get_cart_item.return_value = None
    mock_cart_dao.add_item.return_value = True

    service = CartService()
    result = service.add_to_cart(1, 1, 2)

    assert result is True
    mock_cart_dao.add_item.assert_called_once_with(1, 1, 2)


@patch("app.services.cart_service.CartDAO")
def test_add_to_cart_invalid_inputs(mock_cart_dao_class):
    service = CartService()

    with pytest.raises(CartValidationError, match="Invalid user ID"):
        service.add_to_cart(-1, 1, 1)

    with pytest.raises(CartValidationError, match="Invalid product ID"):
        service.add_to_cart(1, 0, 1)

    with pytest.raises(CartValidationError, match="Quantity must be greater than zero"):
        service.add_to_cart(1, 1, 0)


@patch("app.services.cart_service.ProductDAO")
@patch("app.services.cart_service.CartDAO")
def test_add_to_cart_product_not_found(mock_cart_dao_class, mock_product_dao_class):
    mock_product_dao = mock_product_dao_class.return_value
    mock_product_dao.get_product_by_id.return_value = None

    service = CartService()
    with pytest.raises(CartValidationError, match="Product not found or inactive"):
        service.add_to_cart(1, 999, 1)


@patch("app.services.cart_service.ProductDAO")
@patch("app.services.cart_service.CartDAO")
def test_add_to_cart_insufficient_stock(mock_cart_dao_class, mock_product_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_product = Product(
        product_id=1,
        product_name="Laptop",
        category_id=1,
        description="Gaming laptop",
        price=75000.0,
        stock_quantity=3
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    mock_cart_dao.get_cart_item.return_value = None

    service = CartService()
    with pytest.raises(InsufficientStockError, match="Only 3 items available"):
        service.add_to_cart(1, 1, 5)


@patch("app.services.cart_service.ProductDAO")
@patch("app.services.cart_service.CartDAO")
def test_add_to_cart_existing_item_exceeds_stock(mock_cart_dao_class, mock_product_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_product = Product(
        product_id=1,
        product_name="Laptop",
        category_id=1,
        description="Gaming laptop",
        price=75000.0,
        stock_quantity=5
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    mock_cart_dao.get_cart_item.return_value = {"quantity": 4}

    service = CartService()
    with pytest.raises(InsufficientStockError, match="Only 5 items available"):
        service.add_to_cart(1, 1, 2)


# ============================================================
# UPDATE QUANTITY & REMOVE
# ============================================================

@patch("app.services.cart_service.ProductDAO")
@patch("app.services.cart_service.CartDAO")
def test_update_quantity_success(mock_cart_dao_class, mock_product_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_product_dao = mock_product_dao_class.return_value

    mock_product = Product(
        product_id=1,
        product_name="Mouse",
        category_id=1,
        description="Mouse",
        price=500.0,
        stock_quantity=10
    )
    mock_product_dao.get_product_by_id.return_value = mock_product
    mock_cart_dao.get_cart_item.return_value = {"quantity": 2}
    mock_cart_dao.update_item_quantity.return_value = True

    service = CartService()
    result = service.update_quantity(1, 1, 4)

    assert result is True
    mock_cart_dao.update_item_quantity.assert_called_once_with(1, 1, 4)


@patch("app.services.cart_service.CartDAO")
def test_remove_from_cart_success(mock_cart_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_cart_dao.get_cart_item.return_value = {"quantity": 1}
    mock_cart_dao.remove_item.return_value = True

    service = CartService()
    result = service.remove_from_cart(1, 1)

    assert result is True
    mock_cart_dao.remove_item.assert_called_once_with(1, 1)


@patch("app.services.cart_service.CartDAO")
def test_clear_cart_success(mock_cart_dao_class):
    mock_cart_dao = mock_cart_dao_class.return_value
    mock_cart_dao.clear_cart.return_value = True

    service = CartService()
    result = service.clear_cart(1)

    assert result is True
    mock_cart_dao.clear_cart.assert_called_once_with(1)
