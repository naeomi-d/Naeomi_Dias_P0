from app.utils.logger import get_logger
from app.dao.product_dao import ProductDAO
from app.exceptions.product_exceptions import ProductValidationError

class ProductService:

    def __init__(self):
        self.product_dao = ProductDAO()
        self.logger = get_logger("ProductService")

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

        product_id = self.product_dao.add_product(product)

        self.logger.info(
            "Product added successfully | product_id=%s | product_name=%s",
            product_id,
            product.product_name
        )

        return product_id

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
    
    def get_all_products_for_admin(self):
        return self.product_dao.get_all_products_for_admin()
    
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

        self.logger.info(
            "Product updated successfully | product_id=%s",
            product.product_id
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

        self.logger.warning(
            "Product deactivated | product_id=%s",
            product_id
        )

        return True

    def reactivate_product(self, product_id):

        if product_id <= 0:
            raise ProductValidationError(
                "Invalid product ID"
            )

        existing_product = self.product_dao.get_product_by_id_any_status(
            product_id
        )

        if existing_product is None:
            raise ProductValidationError(
                "Product not found"
            )

        if existing_product["is_active"]:
            raise ProductValidationError(
                "Product is already active"
            )

        reactivated = self.product_dao.reactivate_product(
    product_id)

        if not reactivated:
            raise ProductValidationError(
                "Product could not be reactivated"
            )

        self.logger.info(
            "Product reactivated | product_id=%s",
            product_id
        )

        return True

    def search_and_filter(
        self,
        keyword=None,
        category_id=None,
        min_price=None,
        max_price=None,
        page=1,
        page_size=5,
        is_admin=False
    ):
        if page < 1:
            raise ProductValidationError("Page number must be 1 or greater")

        if page_size < 1:
            raise ProductValidationError("Page size must be 1 or greater")

        if keyword is not None:
            keyword = keyword.strip()
            if not keyword:
                keyword = None

        if category_id is not None and category_id <= 0:
            raise ProductValidationError("Invalid category ID")

        if min_price is not None:
            if min_price < 0:
                raise ProductValidationError("Minimum price cannot be negative")

        if max_price is not None:
            if max_price < 0:
                raise ProductValidationError("Maximum price cannot be negative")

        if min_price is not None and max_price is not None:
            if min_price > max_price:
                raise ProductValidationError("Minimum price cannot exceed maximum price")

        total_count = self.product_dao.count_products(
            keyword=keyword,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            is_admin=is_admin
        )

        total_pages = max(1, (total_count + page_size - 1) // page_size) if total_count > 0 else 1

        products = self.product_dao.search_and_filter_products(
            keyword=keyword,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            page=page,
            page_size=page_size,
            is_admin=is_admin
        )

        return {
            "products": products,
            "total_count": total_count,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }