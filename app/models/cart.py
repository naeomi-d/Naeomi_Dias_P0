class CartItem:

    def __init__(
        self,
        cart_item_id=None,
        cart_id=None,
        product_id=None,
        quantity=1,
        product_name=None,
        unit_price=None,
        subtotal=None
    ):
        self.cart_item_id = cart_item_id
        self.cart_id = cart_id
        self.product_id = product_id
        self.quantity = quantity
        self.product_name = product_name
        self.unit_price = unit_price
        self.subtotal = subtotal if subtotal is not None else (
            (unit_price * quantity) if unit_price is not None else None
        )


class Cart:

    def __init__(
        self,
        cart_id=None,
        user_id=None,
        items=None,
        created_at=None,
        updated_at=None
    ):
        self.cart_id = cart_id
        self.user_id = user_id
        self.items = items if items is not None else []
        self.created_at = created_at
        self.updated_at = updated_at

    @property
    def total_amount(self):
        return sum(
            item.subtotal for item in self.items
            if item.subtotal is not None
        )

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items)