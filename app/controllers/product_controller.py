from app.services.product_service import ProductService
from app.models.product import Product
from app.exceptions.product_exceptions import ProductValidationError

class ProductController:

    def __init__(self):
        self.product_service = ProductService()

    def add_product(self):

        print("\n--- Add Product ---")

        product_name = input("Enter product name: ").strip()

        description = input("Enter description: ").strip()

        try:
            price = float(input("Enter price: "))
            stock_quantity = int(input("Enter stock quantity: "))
            category_id = int(input("Enter category ID: "))

            product = Product(
                category_id=category_id,
                product_name=product_name,
                description=description,
                price=price,
                stock_quantity=stock_quantity
            )

            product_id = self.product_service.add_product(product)

            print(
                f"Product added successfully. "
                f"Product ID: {product_id}"
            )

        except ValueError:
            print("Invalid input. Please enter valid numbers.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def get_all_products(self):

        print("\n--- Product Catalog ---")

        try:
            products = self.product_service.get_all_products()

            if not products:
                print("No products available.")
                return

            for product in products:
                print(
                    f"ID: {product.product_id} | "
                    f"Name: {product.product_name} | "
                    f"Price: ₹{product.price} | "
                    f"Stock: {product.stock_quantity} | "
                    f"Category ID: {product.category_id}"
                )

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def get_product_by_id(self):

        print("\n--- Product Details ---")

        try:
            product_id = int(input("Enter product ID: "))

            product = self.product_service.get_product_by_id(product_id)

            print(f"\nProduct ID: {product.product_id}")
            print(f"Name: {product.product_name}")
            print(f"Description: {product.description}")
            print(f"Price: ₹{product.price}")
            print(f"Stock: {product.stock_quantity}")
            print(f"Category ID: {product.category_id}")

        except ValueError:
            print("Invalid product ID. Please enter a number.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def update_product(self):

        print("\n--- Update Product ---")

        try:
            product_id = int(input("Enter product ID: "))

            product_name = input("Enter new product name: ").strip()
            description = input("Enter new description: ").strip()
            price = float(input("Enter new price: "))
            stock_quantity = int(input("Enter new stock quantity: "))
            category_id = int(input("Enter new category ID: "))

            product = Product(
                category_id=category_id,
                product_name=product_name,
                description=description,
                price=price,
                stock_quantity=stock_quantity,
                product_id=product_id
            )

            self.product_service.update_product(product)

            print("Product updated successfully.")

        except ValueError:
            print("Invalid input. Please enter valid values.")

        except ProductValidationError as e:
            print(f"Product error: {e}")

    def deactivate_product(self):

        print("\n--- Deactivate Product ---")

        try:
            product_id = int(input("Enter product ID: "))

            self.product_service.deactivate_product(product_id)

            print("Product deactivated successfully.")

        except ValueError:
            print("Invalid product ID. Please enter a number.")

        except ProductValidationError as e:
            print(f"Product error: {e}")