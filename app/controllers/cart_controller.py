from app.services.cart_service import CartService
from app.exceptions.cart_exceptions import (
    CartValidationError,
    InsufficientStockError,
    EmptyCartError
)


class CartController:

    def __init__(self):
        self.cart_service = CartService()

    def view_cart(self, user_id):

        print("\n--- Your Cart ---")

        try:
            items = self.cart_service.get_cart(user_id)

            if not items:
                print("Your cart is empty.")
                return

            total = 0

            for item in items:

                print(
                    f"Product ID: {item['product_id']} | "
                    f"Name: {item['product_name']} | "
                    f"Quantity: {item['quantity']} | "
                    f"Unit Price: ₹{item['unit_price']} | "
                    f"Subtotal: ₹{item['subtotal']}"
                )

                total += item["subtotal"]

            print("--------------------------------")
            print(f"Cart Total: ₹{total}")

        except CartValidationError as e:
            print(f"Cart error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def add_to_cart(self, user_id):

        print("\n--- Add Product to Cart ---")

        try:
            product_id = int(
                input("Enter product ID: ")
            )

            quantity = int(
                input("Enter quantity: ")
            )

            self.cart_service.add_to_cart(
                user_id,
                product_id,
                quantity
            )

            print("Product added to cart successfully.")

        except ValueError:
            print("Invalid input. Please enter valid numbers for product ID and quantity.")
        except (InsufficientStockError, CartValidationError) as e:
            print(f"Cart error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def update_quantity(self, user_id):

        print("\n--- Update Cart Quantity ---")

        try:
            product_id = int(
                input("Enter product ID: ")
            )

            quantity = int(
                input("Enter new quantity: ")
            )

            self.cart_service.update_quantity(
                user_id,
                product_id,
                quantity
            )

            print("Cart quantity updated successfully.")

        except ValueError:
            print("Invalid input. Please enter valid numbers.")
        except (InsufficientStockError, CartValidationError) as e:
            print(f"Cart error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def remove_from_cart(self, user_id):

        print("\n--- Remove Product from Cart ---")

        try:
            product_id = int(
                input("Enter product ID: ")
            )

            self.cart_service.remove_from_cart(
                user_id,
                product_id
            )

            print("Product removed from cart successfully.")

        except ValueError:
            print("Invalid product ID. Please enter a valid number.")
        except CartValidationError as e:
            print(f"Cart error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def clear_cart(self, user_id):

        print("\n--- Clear Cart ---")

        try:
            self.cart_service.clear_cart(user_id)

            print("Cart cleared successfully.")

        except CartValidationError as e:
            print(f"Cart error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")