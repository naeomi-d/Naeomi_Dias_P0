from config.database import get_connection


class CartDAO:

    def get_or_create_cart(self, user_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                cart_id,
                user_id,
                created_at,
                updated_at
            FROM carts
            WHERE user_id = %s
        """

        cursor.execute(query, (user_id,))

        cart = cursor.fetchone()

        if cart is None:

            insert_query = """
                INSERT INTO carts (user_id)
                VALUES (%s)
            """

            cursor.execute(insert_query, (user_id,))
            connection.commit()

            cart_id = cursor.lastrowid

            cursor.execute(query, (user_id,))
            cart = cursor.fetchone()

        cursor.close()
        connection.close()

        return cart

    def get_cart_items(self, user_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                ci.cart_item_id,
                ci.cart_id,
                ci.product_id,
                ci.quantity,
                p.product_name,
                p.price AS unit_price,
                (ci.quantity * p.price) AS subtotal
            FROM cart_items ci
            INNER JOIN carts c
                ON ci.cart_id = c.cart_id
            INNER JOIN products p
                ON ci.product_id = p.product_id
            WHERE c.user_id = %s
              AND p.is_active = TRUE
            ORDER BY ci.cart_item_id
        """

        cursor.execute(query, (user_id,))

        items = cursor.fetchall()

        cursor.close()
        connection.close()

        return items

    def get_cart_item(self, user_id, product_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                ci.cart_item_id,
                ci.cart_id,
                ci.product_id,
                ci.quantity
            FROM cart_items ci
            INNER JOIN carts c
                ON ci.cart_id = c.cart_id
            WHERE c.user_id = %s
              AND ci.product_id = %s
        """

        cursor.execute(query, (user_id, product_id))

        item = cursor.fetchone()

        cursor.close()
        connection.close()

        return item

    def add_item(self, user_id, product_id, quantity):

        connection = get_connection()

        if connection is None:
            return False

        cursor = connection.cursor()

        cart_query = """
            SELECT cart_id
            FROM carts
            WHERE user_id = %s
        """

        cursor.execute(cart_query, (user_id,))
        cart = cursor.fetchone()

        if cart is None:

            cursor.execute(
                "INSERT INTO carts (user_id) VALUES (%s)",
                (user_id,)
            )

            cart_id = cursor.lastrowid

        else:
            cart_id = cart[0]

        query = """
            INSERT INTO cart_items
            (
                cart_id,
                product_id,
                quantity
            )
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                quantity = quantity + VALUES(quantity)
        """

        cursor.execute(
            query,
            (cart_id, product_id, quantity)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return True

    def update_item_quantity(
        self,
        user_id,
        product_id,
        quantity
    ):

        connection = get_connection()

        if connection is None:
            return False

        cursor = connection.cursor()

        query = """
            UPDATE cart_items ci
            INNER JOIN carts c
                ON ci.cart_id = c.cart_id
            SET ci.quantity = %s
            WHERE c.user_id = %s
              AND ci.product_id = %s
        """

        cursor.execute(
            query,
            (quantity, user_id, product_id)
        )

        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def remove_item(self, user_id, product_id):

        connection = get_connection()

        if connection is None:
            return False

        cursor = connection.cursor()

        query = """
            DELETE ci
            FROM cart_items ci
            INNER JOIN carts c
                ON ci.cart_id = c.cart_id
            WHERE c.user_id = %s
              AND ci.product_id = %s
        """

        cursor.execute(
            query,
            (user_id, product_id)
        )

        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def clear_cart(self, user_id, connection=None):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        try:
            query = """
                DELETE ci
                FROM cart_items ci
                INNER JOIN carts c
                    ON ci.cart_id = c.cart_id
                WHERE c.user_id = %s
            """

            cursor.execute(query, (user_id,))

            if should_close:
                connection.commit()

            return True
        finally:
            cursor.close()
            if should_close:
                connection.close()