class Product:
    def __init__(
        self,
        product_name,
        description,
        price,
        stock_quantity,
        category_id,
        product_id=None
    ):
        self.product_id = product_id
        self.product_name = product_name
        self.description = description
        self.price = price
        self.stock_quantity = stock_quantity
        self.category_id = category_id