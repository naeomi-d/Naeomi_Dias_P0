from app.dao.product_dao import ProductDAO
from app.exceptions.product_exceptions import ProductValidationError

class ProductService:

    def __init__(self):
        self.product_dao = ProductDAO()

    def add_product(self, product):

        if not product.product_name.strip():
            raise ProductValidationError(
                "Product name cannot be empty"
            )

        if product.price <= 0:
            raise ProductValidationError(
                "Product price must be greater than zero"
            )

        if product.stock_quantity < 0:
            raise ProductValidationError(
                "Stock quantity cannot be negative"
            )

        if product.category_id <= 0:
            raise ProductValidationError(
                "Invalid category ID"
            )

        return self.product_dao.add_product(product)

    def get_all_products(self):
        return self.product_dao.get_all_products()

    def get_product_by_id(self, product_id):

        if product_id <= 0:
            raise ProductValidationError(
                "Invalid product ID"
            )

        product = self.product_dao.get_product_by_id(product_id)

        if product is None:
            raise ProductValidationError(
                "Product not found"
            )

        return product

    def update_product(self, product):

        if product.product_id is None or product.product_id <= 0:
            raise ProductValidationError(
                "Invalid product ID"
            )

        if not product.product_name.strip():
            raise ProductValidationError(
                "Product name cannot be empty"
            )

        if product.price <= 0:
            raise ProductValidationError(
                "Product price must be greater than zero"
            )

        if product.stock_quantity < 0:
            raise ProductValidationError(
                "Stock quantity cannot be negative"
            )

        if product.category_id <= 0:
            raise ProductValidationError(
                "Invalid category ID"
            )

        existing_product = self.product_dao.get_product_by_id(
            product.product_id
        )

        if existing_product is None:
            raise ProductValidationError(
                "Product not found"
            )

        updated = self.product_dao.update_product(product)

        if not updated:
            raise ProductValidationError(
                "Product could not be updated"
            )

        return True
    
    def deactivate_product(self, product_id):

        if product_id <= 0:
            raise ProductValidationError(
                "Invalid product ID"
            )

        existing_product = self.product_dao.get_product_by_id(
            product_id
        )

        if existing_product is None:
            raise ProductValidationError(
                "Product not found"
            )

        deactivated = self.product_dao.deactivate_product(
            product_id
        )

        if not deactivated:
            raise ProductValidationError(
                "Product could not be deactivated"
            )

        return True