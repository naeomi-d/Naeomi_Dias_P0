from app.services.order_service import OrderService
from app.services.invoice_service import InvoiceService
from app.exceptions.order_exceptions import (
    OrderValidationError,
    OrderNotFoundError,
    InvalidOrderStatusError
)
from app.exceptions.cart_exceptions import EmptyCartError, InsufficientStockError


class OrderController:

    def __init__(self):
        self.order_service = OrderService()
        self.invoice_service = InvoiceService()

    def place_order(self, user_id):

        print("\n--- Place Order ---")

        try:
            order_id = self.order_service.place_order(user_id)

            print(
                f"\n>> Order placed successfully!"
                f"\n   Order ID: #{order_id}"
            )

            # Automatically generate Tax Invoice
            try:
                inv = self.invoice_service.generate_invoice(order_id, user_id=user_id)
                print(f"   Tax Invoice Generated : {inv['file_path']}")
                print(f"   Invoice Number        : {inv['invoice_number']}")
            except Exception as inv_err:
                print(f"   (Invoice generation notice: {inv_err})")

        except (EmptyCartError, InsufficientStockError, OrderValidationError) as e:
            print(f"Order error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def view_my_orders(self, user_id):

        print("\n--- My Orders ---")

        try:
            orders = self.order_service.get_my_orders(user_id)

            if not orders:
                print("You have no orders.")
                return

            for order in orders:
                print(
                    f"Order ID: #{order['order_id']} | "
                    f"Total: ₹{order['total_amount']} | "
                    f"Status: {order['status']} | "
                    f"Date: {order['created_at']}"
                )

        except OrderValidationError as e:
            print(f"Order error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def view_order_details(self, user_id):

        print("\n--- Order Details ---")

        try:
            order_id = int(
                input("Enter order ID: ")
            )

            result = self.order_service.get_order_details(
                user_id,
                order_id
            )

            order = result["order"]
            items = result["items"]

            print("\nOrder Information")
            print("-----------------")
            print(f"Order ID: #{order['order_id']}")
            print(f"Total Amount: ₹{order['total_amount']}")
            print(f"Status: {order['status']}")
            print(f"Created At: {order['created_at']}")

            print("\nOrder Items")
            print("-----------")

            for item in items:
                print(
                    f"Product ID: {item['product_id']} | "
                    f"Product Name: {item['product_name']} | "
                    f"Quantity: {item['quantity']} | "
                    f"Price: ₹{item['unit_price']} | "
                    f"Subtotal: ₹{item['subtotal']}"
                )

        except ValueError:
            print("Invalid order ID. Please enter a valid number.")
        except OrderNotFoundError as e:
            print(f"Order error: {e}")
        except OrderValidationError as e:
            print(f"Order error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def cancel_order(self, user_id):

        print("\n--- Cancel Order ---")

        try:
            order_id = int(
                input("Enter order ID: ")
            )

            self.order_service.cancel_order(
                user_id,
                order_id
            )

            print(f"Order #{order_id} cancelled successfully. Inventory restored.")

        except ValueError:
            print("Invalid order ID. Please enter a valid number.")
        except (OrderNotFoundError, InvalidOrderStatusError, OrderValidationError) as e:
            print(f"Order error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def download_invoice(self, user_id=None):

        print("\n==============================================")
        print("          TAX INVOICE GENERATOR")
        print("==============================================")

        try:
            order_id = int(input("Enter Order ID to generate/print invoice: "))

            inv = self.invoice_service.generate_invoice(order_id, user_id=user_id)

            print(f"\n>> Invoice generated and saved to: {inv['file_path']}")
            print("\n" + inv["invoice_text"])

        except ValueError:
            print("Invalid order ID. Please enter a valid integer.")
        except (OrderNotFoundError, OrderValidationError) as e:
            print(f"Invoice error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")