from app.dao.cart_dao import CartDAO
from app.dao.product_dao import ProductDAO
from app.exceptions.cart_exceptions import (
    CartValidationError,
    InsufficientStockError
)
from app.utils.logger import get_logger


class CartService:

    def __init__(self):
        self.cart_dao = CartDAO()
        self.product_dao = ProductDAO()
        self.logger = get_logger("CartService")

    def get_cart(self, user_id):

        if user_id <= 0:
            raise CartValidationError("Invalid user ID")

        return self.cart_dao.get_cart_items(user_id)

    def add_to_cart(self, user_id, product_id, quantity):

        if user_id <= 0:
            raise CartValidationError("Invalid user ID")

        if product_id <= 0:
            raise CartValidationError("Invalid product ID")

        if quantity <= 0:
            raise CartValidationError(
                "Quantity must be greater than zero"
            )

        product = self.product_dao.get_product_by_id(product_id)

        if product is None:
            raise CartValidationError(
                "Product not found or inactive"
            )

        existing_item = self.cart_dao.get_cart_item(
            user_id,
            product_id
        )

        current_quantity = 0

        if existing_item is not None:
            current_quantity = existing_item["quantity"]

        total_quantity = current_quantity + quantity

        if total_quantity > product.stock_quantity:
            raise InsufficientStockError(
                f"Only {product.stock_quantity} items "
                f"available in stock"
            )

        result = self.cart_dao.add_item(
            user_id,
            product_id,
            quantity
        )

        self.logger.info(
            "Item added to cart | user_id=%s | product_id=%s | quantity=%s",
            user_id,
            product_id,
            quantity
        )

        return result

    def update_quantity(
        self,
        user_id,
        product_id,
        quantity
    ):

        if user_id <= 0:
            raise CartValidationError("Invalid user ID")

        if product_id <= 0:
            raise CartValidationError("Invalid product ID")

        if quantity <= 0:
            raise CartValidationError(
                "Quantity must be greater than zero"
            )

        product = self.product_dao.get_product_by_id(
            product_id
        )

        if product is None:
            raise CartValidationError(
                "Product not found or inactive"
            )

        if quantity > product.stock_quantity:
            raise InsufficientStockError(
                f"Only {product.stock_quantity} items "
                f"available in stock"
            )

        item = self.cart_dao.get_cart_item(
            user_id,
            product_id
        )

        if item is None:
            raise CartValidationError(
                "Product is not in the cart"
            )

        updated = self.cart_dao.update_item_quantity(
            user_id,
            product_id,
            quantity
        )

        if not updated:
            raise CartValidationError(
                "Cart item could not be updated"
            )

        self.logger.info(
            "Cart quantity updated | user_id=%s | product_id=%s | quantity=%s",
            user_id,
            product_id,
            quantity
        )

        return True

    def remove_from_cart(
        self,
        user_id,
        product_id
    ):

        if user_id <= 0:
            raise CartValidationError("Invalid user ID")

        if product_id <= 0:
            raise CartValidationError("Invalid product ID")

        item = self.cart_dao.get_cart_item(
            user_id,
            product_id
        )

        if item is None:
            raise CartValidationError(
                "Product is not in the cart"
            )

        removed = self.cart_dao.remove_item(
            user_id,
            product_id
        )

        if not removed:
            raise CartValidationError(
                "Product could not be removed from cart"
            )

        self.logger.info(
            "Product removed from cart | user_id=%s | product_id=%s",
            user_id,
            product_id
        )

        return True

    def clear_cart(self, user_id):

        if user_id <= 0:
            raise CartValidationError("Invalid user ID")

        result = self.cart_dao.clear_cart(user_id)

        self.logger.info(
            "Cart cleared | user_id=%s",
            user_id
        )

        return result