class Product:
    def __init__(
        self,
        category_id,
        product_name,
        description,
        price,
        stock_quantity,
        product_id=None,
        is_active=True,
        created_at=None,
        updated_at=None
    ):
        self.product_id = product_id
        self.category_id = category_id
        self.product_name = product_name
        self.description = description
        self.price = price
        self.stock_quantity = stock_quantity
        self.is_active = is_active
        self.created_at = created_at
        self.updated_at = updated_at