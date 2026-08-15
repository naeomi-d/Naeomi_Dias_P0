from unittest.mock import MagicMock, patch

import pytest

from app.models.product import Product
from app.services.product_service import ProductService
from app.exceptions.product_exceptions import ProductValidationError


# ============================================================
# ADD PRODUCT
# ============================================================

@patch("app.services.product_service.ProductDAO")
def test_add_product_success(mock_dao_class):

    mock_dao = mock_dao_class.return_value
    mock_dao.add_product.return_value = 10

    service = ProductService()

    product = Product(
        category_id=1,
        product_name="Wireless Mouse",
        description="Good quality mouse",
        price=799.00,
        stock_quantity=20
    )

    result = service.add_product(product)

    assert result == 10
    mock_dao.add_product.assert_called_once_with(product)


@patch("app.services.product_service.ProductDAO")
def test_add_product_empty_name(mock_dao_class):

    service = ProductService()

    product = Product(
        category_id=1,
        product_name="",
        description="Test product",
        price=500,
        stock_quantity=10
    )

    with pytest.raises(
        ProductValidationError,
        match="Product name cannot be empty"
    ):
        service.add_product(product)


@patch("app.services.product_service.ProductDAO")
def test_add_product_price_zero(mock_dao_class):

    service = ProductService()

    product = Product(
        category_id=1,
        product_name="Mouse",
        description="Test product",
        price=0,
        stock_quantity=10
    )

    with pytest.raises(
        ProductValidationError,
        match="Product price must be greater than zero"
    ):
        service.add_product(product)


@patch("app.services.product_service.ProductDAO")
def test_add_product_negative_price(mock_dao_class):

    service = ProductService()

    product = Product(
        category_id=1,
        product_name="Mouse",
        description="Test product",
        price=-100,
        stock_quantity=10
    )

    with pytest.raises(
        ProductValidationError,
        match="Product price must be greater than zero"
    ):
        service.add_product(product)


@patch("app.services.product_service.ProductDAO")
def test_add_product_negative_stock(mock_dao_class):

    service = ProductService()

    product = Product(
        category_id=1,
        product_name="Mouse",
        description="Test product",
        price=500,
        stock_quantity=-1
    )

    with pytest.raises(
        ProductValidationError,
        match="Stock quantity cannot be negative"
    ):
        service.add_product(product)


@patch("app.services.product_service.ProductDAO")
def test_add_product_invalid_category(mock_dao_class):

    service = ProductService()

    product = Product(
        category_id=0,
        product_name="Mouse",
        description="Test product",
        price=500,
        stock_quantity=10
    )

    with pytest.raises(
        ProductValidationError,
        match="Invalid category ID"
    ):
        service.add_product(product)


# ============================================================
# GET ALL PRODUCTS
# ============================================================

@patch("app.services.product_service.ProductDAO")
def test_get_all_products(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    expected_products = [
        {
            "product_id": 1,
            "product_name": "Laptop"
        },
        {
            "product_id": 2,
            "product_name": "Mouse"
        }
    ]

    mock_dao.get_all_products.return_value = expected_products

    service = ProductService()

    result = service.get_all_products()

    assert result == expected_products
    mock_dao.get_all_products.assert_called_once()


# ============================================================
# GET PRODUCT BY ID
# ============================================================

@patch("app.services.product_service.ProductDAO")
def test_get_product_by_id_success(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    expected_product = {
        "product_id": 5,
        "product_name": "Headphones"
    }

    mock_dao.get_product_by_id.return_value = expected_product

    service = ProductService()

    result = service.get_product_by_id(5)

    assert result == expected_product
    mock_dao.get_product_by_id.assert_called_once_with(5)


@patch("app.services.product_service.ProductDAO")
def test_get_product_by_id_invalid_id(mock_dao_class):

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Invalid product ID"
    ):
        service.get_product_by_id(0)


@patch("app.services.product_service.ProductDAO")
def test_get_product_by_id_negative_id(mock_dao_class):

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Invalid product ID"
    ):
        service.get_product_by_id(-5)


@patch("app.services.product_service.ProductDAO")
def test_get_product_by_id_not_found(mock_dao_class):

    mock_dao = mock_dao_class.return_value
    mock_dao.get_product_by_id.return_value = None

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product not found"
    ):
        service.get_product_by_id(999)


# ============================================================
# UPDATE PRODUCT
# ============================================================

def create_valid_product():

    return Product(
        product_id=5,
        category_id=1,
        product_name="Updated Headphones",
        description="Updated description",
        price=999.00,
        stock_quantity=25
    )


@patch("app.services.product_service.ProductDAO")
def test_update_product_success(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id.return_value = {
        "product_id": 5,
        "product_name": "Old Headphones"
    }

    mock_dao.update_product.return_value = True

    service = ProductService()

    product = create_valid_product()

    result = service.update_product(product)

    assert result is True

    mock_dao.get_product_by_id.assert_called_once_with(5)
    mock_dao.update_product.assert_called_once_with(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_invalid_id(mock_dao_class):

    service = ProductService()

    product = create_valid_product()
    product.product_id = 0

    with pytest.raises(
        ProductValidationError,
        match="Invalid product ID"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_empty_name(mock_dao_class):

    service = ProductService()

    product = create_valid_product()
    product.product_name = ""

    with pytest.raises(
        ProductValidationError,
        match="Product name cannot be empty"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_zero_price(mock_dao_class):

    service = ProductService()

    product = create_valid_product()
    product.price = 0

    with pytest.raises(
        ProductValidationError,
        match="Product price must be greater than zero"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_negative_stock(mock_dao_class):

    service = ProductService()

    product = create_valid_product()
    product.stock_quantity = -10

    with pytest.raises(
        ProductValidationError,
        match="Stock quantity cannot be negative"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_invalid_category(mock_dao_class):

    service = ProductService()

    product = create_valid_product()
    product.category_id = 0

    with pytest.raises(
        ProductValidationError,
        match="Invalid category ID"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_not_found(mock_dao_class):

    mock_dao = mock_dao_class.return_value
    mock_dao.get_product_by_id.return_value = None

    service = ProductService()

    product = create_valid_product()

    with pytest.raises(
        ProductValidationError,
        match="Product not found"
    ):
        service.update_product(product)


@patch("app.services.product_service.ProductDAO")
def test_update_product_failed(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id.return_value = {
        "product_id": 5,
        "product_name": "Headphones"
    }

    mock_dao.update_product.return_value = False

    service = ProductService()

    product = create_valid_product()

    with pytest.raises(
        ProductValidationError,
        match="Product could not be updated"
    ):
        service.update_product(product)


# DEACTIVATE PRODUCT

@patch("app.services.product_service.ProductDAO")
def test_deactivate_product_success(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id.return_value = {
        "product_id": 5,
        "product_name": "Headphones"
    }

    mock_dao.deactivate_product.return_value = True

    service = ProductService()

    result = service.deactivate_product(5)

    assert result is True

    mock_dao.get_product_by_id.assert_called_once_with(5)
    mock_dao.deactivate_product.assert_called_once_with(5)


@patch("app.services.product_service.ProductDAO")
def test_deactivate_product_invalid_id(mock_dao_class):

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Invalid product ID"
    ):
        service.deactivate_product(0)


@patch("app.services.product_service.ProductDAO")
def test_deactivate_product_not_found(mock_dao_class):

    mock_dao = mock_dao_class.return_value
    mock_dao.get_product_by_id.return_value = None

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product not found"
    ):
        service.deactivate_product(999)


@patch("app.services.product_service.ProductDAO")
def test_deactivate_product_failed(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id.return_value = {
        "product_id": 5,
        "product_name": "Headphones"
    }

    mock_dao.deactivate_product.return_value = False

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product could not be deactivated"
    ):
        service.deactivate_product(5)


# REACTIVATE PRODUCT


@patch("app.services.product_service.ProductDAO")
def test_reactivate_product_success(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id_any_status.return_value = {
        "product_id": 5,
        "product_name": "Headphones",
        "is_active": False
    }

    mock_dao.reactivate_product.return_value = True

    service = ProductService()

    result = service.reactivate_product(5)

    assert result is True

    mock_dao.get_product_by_id_any_status.assert_called_once_with(5)
    mock_dao.reactivate_product.assert_called_once_with(5)


@patch("app.services.product_service.ProductDAO")
def test_reactivate_product_invalid_id(mock_dao_class):

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Invalid product ID"
    ):
        service.reactivate_product(0)


@patch("app.services.product_service.ProductDAO")
def test_reactivate_product_not_found(mock_dao_class):

    mock_dao = mock_dao_class.return_value
    mock_dao.get_product_by_id_any_status.return_value = None

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product not found"
    ):
        service.reactivate_product(999)


@patch("app.services.product_service.ProductDAO")
def test_reactivate_product_already_active(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id_any_status.return_value = {
        "product_id": 5,
        "product_name": "Headphones",
        "is_active": True
    }

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product is already active"
    ):
        service.reactivate_product(5)


@patch("app.services.product_service.ProductDAO")
def test_reactivate_product_failed(mock_dao_class):

    mock_dao = mock_dao_class.return_value

    mock_dao.get_product_by_id_any_status.return_value = {
        "product_id": 5,
        "product_name": "Headphones",
        "is_active": False
    }

    mock_dao.reactivate_product.return_value = False

    service = ProductService()

    with pytest.raises(
        ProductValidationError,
        match="Product could not be reactivated"
    ):
        service.reactivate_product(5)


# ============================================================
# SEARCH, FILTER & PAGINATION
# ============================================================

@patch("app.services.product_service.ProductDAO")
def test_search_and_filter_success(mock_dao_class):
    mock_dao = mock_dao_class.return_value
    mock_dao.count_products.return_value = 12
    mock_dao.search_and_filter_products.return_value = [
        {"product_id": 1, "product_name": "Laptop", "price": 75000}
    ]

    service = ProductService()
    result = service.search_and_filter(
        keyword="lap",
        category_id=1,
        min_price=1000,
        max_price=80000,
        page=2,
        page_size=5
    )

    assert result["total_count"] == 12
    assert result["total_pages"] == 3
    assert result["page"] == 2
    assert result["page_size"] == 5
    assert len(result["products"]) == 1
    mock_dao.count_products.assert_called_once_with(
        keyword="lap",
        category_id=1,
        min_price=1000,
        max_price=80000,
        is_admin=False
    )


@patch("app.services.product_service.ProductDAO")
def test_search_and_filter_invalid_page(mock_dao_class):
    service = ProductService()
    with pytest.raises(ProductValidationError, match="Page number must be 1 or greater"):
        service.search_and_filter(page=0)


@patch("app.services.product_service.ProductDAO")
def test_search_and_filter_invalid_price_range(mock_dao_class):
    service = ProductService()
    with pytest.raises(ProductValidationError, match="Minimum price cannot exceed maximum price"):
        service.search_and_filter(min_price=5000, max_price=1000)

    with pytest.raises(ProductValidationError, match="Minimum price cannot be negative"):
        service.search_and_filter(min_price=-10)