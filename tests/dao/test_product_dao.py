from unittest.mock import MagicMock, patch

from app.dao.product_dao import ProductDAO
from app.models.product import Product


# ADD PRODUCT

@patch("app.dao.product_dao.get_connection")
def test_add_product(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.lastrowid = 10

    product = Product(
        category_id=1,
        product_name="Test Mouse",
        description="Test product",
        price=499.00,
        stock_quantity=20
    )

    dao = ProductDAO()

    product_id = dao.add_product(product)

    assert product_id == 10

    mock_cursor.execute.assert_called_once()
    mock_connection.commit.assert_called_once()
    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


@patch("app.dao.product_dao.get_connection")
def test_add_product_when_database_connection_fails(mock_get_connection):

    mock_get_connection.return_value = None

    product = Product(
        category_id=1,
        product_name="Test Mouse",
        description="Test product",
        price=499.00,
        stock_quantity=20
    )

    dao = ProductDAO()

    product_id = dao.add_product(product)

    assert product_id is None



# GET PRODUCT BY ID

@patch("app.dao.product_dao.get_connection")
def test_get_product_by_id_product_found(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = (
        5,
        "Headphones",
        "Premium headphones",
        899.00,
        15,
        1,
        True,
        None,
        None
    )

    dao = ProductDAO()

    product = dao.get_product_by_id(5)

    assert product is not None
    assert product.product_id == 5
    assert product.product_name == "Headphones"
    assert product.description == "Premium headphones"
    assert product.price == 899.00
    assert product.stock_quantity == 15
    assert product.category_id == 1
    assert product.is_active is True

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


@patch("app.dao.product_dao.get_connection")
def test_get_product_by_id_product_does_not_exist(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = None

    dao = ProductDAO()

    product = dao.get_product_by_id(999)

    assert product is None

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


# GET ALL PRODUCTS

@patch("app.dao.product_dao.get_connection")
def test_get_all_products(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        (
            1,
            "Laptop",
            "Gaming laptop",
            75000.00,
            10,
            1,
            True,
            None,
            None
        ),
        (
            2,
            "Mouse",
            "Wireless mouse",
            799.00,
            20,
            1,
            True,
            None,
            None
        )
    ]

    dao = ProductDAO()

    products = dao.get_all_products()

    assert products is not None
    assert len(products) == 2

    assert products[0].product_id == 1
    assert products[0].product_name == "Laptop"

    assert products[1].product_id == 2
    assert products[1].product_name == "Mouse"

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


# UPDATE PRODUCT

@patch("app.dao.product_dao.get_connection")
def test_update_product(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.rowcount = 1

    product = Product(
        category_id=1,
        product_name="Updated Headphones",
        description="Updated premium headphones",
        price=999.00,
        stock_quantity=25,
        product_id=5
    )

    dao = ProductDAO()

    result = dao.update_product(product)

    assert result is True

    mock_cursor.execute.assert_called_once()
    mock_connection.commit.assert_called_once()

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


# DEACTIVATE PRODUCT

@patch("app.dao.product_dao.get_connection")
def test_deactivate_product(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.rowcount = 1

    dao = ProductDAO()

    result = dao.deactivate_product(5)

    assert result is True

    mock_cursor.execute.assert_called_once_with(
        """
            UPDATE products
            SET is_active = FALSE
            WHERE product_id = %s
              AND is_active = TRUE
        """,
        (5,)
    )

    mock_connection.commit.assert_called_once()

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()



# REACTIVATE PRODUCT

@patch("app.dao.product_dao.get_connection")
def test_reactivate_product(mock_get_connection):

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_get_connection.return_value = mock_connection
    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.rowcount = 1

    dao = ProductDAO()

    result = dao.reactivate_product(5)

    assert result is True

    mock_cursor.execute.assert_called_once()

    query, values = mock_cursor.execute.call_args[0]

    assert "UPDATE products" in query
    assert "SET is_active = TRUE" in query
    assert "WHERE product_id = %s" in query
    assert "AND is_active = FALSE" in query

    assert values == (5,)

    mock_connection.commit.assert_called_once()

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()