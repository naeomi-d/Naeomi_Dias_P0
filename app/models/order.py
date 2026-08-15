class OrderItem:

    def __init__(
        self,
        order_item_id=None,
        order_id=None,
        product_id=None,
        quantity=1,
        unit_price=0.0,
        subtotal=0.0,
        product_name=None
    ):
        self.order_item_id = order_item_id
        self.order_id = order_id
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.subtotal = subtotal if subtotal else (quantity * unit_price)
        self.product_name = product_name


class OrderStatusHistory:

    def __init__(
        self,
        history_id=None,
        order_id=None,
        old_status=None,
        new_status=None,
        changed_at=None
    ):
        self.history_id = history_id
        self.order_id = order_id
        self.old_status = old_status
        self.new_status = new_status
        self.changed_at = changed_at


class Order:

    def __init__(
        self,
        order_id=None,
        user_id=None,
        total_amount=0.0,
        status="PENDING",
        created_at=None,
        updated_at=None,
        items=None,
        history=None
    ):
        self.order_id = order_id
        self.user_id = user_id
        self.total_amount = total_amount
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at
        self.items = items if items is not None else []
        self.history = history if history is not None else []
