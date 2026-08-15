from config.database import get_connection
from app.dao.order_dao import OrderDAO
from app.dao.cart_dao import CartDAO
from app.dao.product_dao import ProductDAO
from app.exceptions.order_exceptions import (
    OrderValidationError,
    OrderNotFoundError,
    InvalidOrderStatusError
)
from app.exceptions.cart_exceptions import (
    EmptyCartError,
    InsufficientStockError
)
from app.utils.logger import get_logger
from app.models.order import Order, OrderItem, OrderStatusHistory


class OrderService:

    def __init__(self):
        self.order_dao = OrderDAO()
        self.cart_dao = CartDAO()
        self.product_dao = ProductDAO()
        self.logger = get_logger("OrderService")

    def place_order(self, user_id):

        if user_id <= 0:
            raise OrderValidationError("Invalid user ID")

        # Get customer's cart
        cart_items = self.cart_dao.get_cart_items(user_id)

        if not cart_items:
            raise EmptyCartError(
                "Cannot place order because cart is empty"
            )

        # Validate stock and calculate total
        total_amount = 0
        products_to_order = []

        for item in cart_items:

            product = self.product_dao.get_product_by_id(
                item["product_id"]
            )

            if product is None:
                raise OrderValidationError(
                    f"Product {item['product_id']} is not available"
                )

            if item["quantity"] > product.stock_quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for {product.product_name}"
                )

            total_amount += (
                item["quantity"] * product.price
            )
            products_to_order.append((item, product))

        # Begin atomic transaction
        connection = get_connection()
        if connection is None:
            raise OrderValidationError("Database connection failed")

        try:
            connection.autocommit = False

            # 1. Create order
            order_id = self.order_dao.create_order(
                user_id,
                total_amount,
                connection=connection
            )

            if order_id is None:
                raise OrderValidationError(
                    "Order could not be created"
                )

            # 2. Add order items & 3. Reduce product stock
            for item, product in products_to_order:
                success = self.order_dao.add_order_item(
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    product.price,
                    connection=connection
                )

                if not success:
                    raise OrderValidationError(
                        f"Order item for {product.product_name} could not be created"
                    )

                new_stock = (
                    product.stock_quantity
                    - item["quantity"]
                )

                stock_updated = self.product_dao.update_stock(
                    item["product_id"],
                    new_stock,
                    connection=connection
                )

                if not stock_updated:
                    raise OrderValidationError(
                        f"Stock could not be updated for {product.product_name}"
                    )

            # 4. Add initial status history
            self.order_dao.add_status_history(
                order_id,
                None,
                "PENDING",
                connection=connection
            )

            # 5. Clear cart
            self.cart_dao.clear_cart(user_id, connection=connection)

            # Commit all changes atomically
            connection.commit()

            self.logger.info(
                "Order placed successfully | order_id=%s | user_id=%s | total_amount=%s",
                order_id,
                user_id,
                total_amount
            )

            return order_id

        except Exception as e:
            connection.rollback()
            self.logger.error(
                "Order placement failed and rolled back | user_id=%s | error=%s",
                user_id,
                str(e)
            )
            raise
        finally:
            connection.close()

    def get_my_orders(self, user_id):

        if user_id <= 0:
            raise OrderValidationError("Invalid user ID")

        orders = self.order_dao.get_orders_by_user(user_id)
        if orders is None:
            return []
        return orders

    def get_order_details(self, user_id, order_id):

        if user_id <= 0:
            raise OrderValidationError("Invalid user ID")

        if order_id <= 0:
            raise OrderValidationError("Invalid order ID")

        order = self.order_dao.get_order_by_id(
            order_id,
            user_id
        )

        if order is None:
            raise OrderNotFoundError(
                "Order not found"
            )

        items = self.order_dao.get_order_items(
            order_id
        )

        return {
            "order": order,
            "items": items if items is not None else []
        }

    def cancel_order(self, user_id, order_id):

        if user_id <= 0:
            raise OrderValidationError("Invalid user ID")

        if order_id <= 0:
            raise OrderValidationError("Invalid order ID")

        order = self.order_dao.get_order_by_id(
            order_id,
            user_id
        )

        if order is None:
            raise OrderNotFoundError(
                "Order not found"
            )

        if order["status"] != "PENDING":
            raise InvalidOrderStatusError(
                "Only pending orders can be cancelled"
            )

        # Get order items before cancelling
        order_items = self.order_dao.get_order_items(
            order_id
        )

        if not order_items:
            raise OrderValidationError(
                "Order has no items"
            )

        # Begin atomic transaction
        connection = get_connection()
        if connection is None:
            raise OrderValidationError("Database connection failed")

        try:
            connection.autocommit = False

            # 1. Restore product stock
            for item in order_items:
                restored = self.product_dao.restore_stock(
                    item["product_id"],
                    item["quantity"],
                    connection=connection
                )

                if not restored:
                    raise OrderValidationError(
                        f"Stock could not be restored for {item.get('product_name', 'product')}"
                    )

            # 2. Update order status
            updated = self.order_dao.update_order_status(
                order_id,
                "CANCELLED",
                connection=connection
            )

            if not updated:
                raise OrderValidationError(
                    "Order could not be cancelled"
                )

            # 3. Add status history
            self.order_dao.add_status_history(
                order_id,
                "PENDING",
                "CANCELLED",
                connection=connection
            )

            # Commit all changes atomically
            connection.commit()

            self.logger.info(
                "Order cancelled successfully | order_id=%s | user_id=%s",
                order_id,
                user_id
            )

            return True

        except Exception as e:
            connection.rollback()
            self.logger.error(
                "Order cancellation failed and rolled back | order_id=%s | error=%s",
                order_id,
                str(e)
            )
            raise
        finally:
            connection.close()