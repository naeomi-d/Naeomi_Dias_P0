class Category:

    def __init__(
        self,
        category_name,
        description,
        category_id=None,
        is_active=True,
        created_at=None
    ):
        self.category_id = category_id
        self.category_name = category_name
        self.description = description
        self.is_active = is_active
        self.created_at = created_at