from config.database import get_connection


class OrderDAO:

    def create_order(self, user_id, total_amount, connection=None):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return None

        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO orders
                (
                    user_id,
                    total_amount,
                    status
                )
                VALUES (%s, %s, %s)
            """
            cursor.execute(
                query,
                (user_id, total_amount, "PENDING")
            )
            if should_close:
                connection.commit()

            return cursor.lastrowid
        finally:
            cursor.close()
            if should_close:
                connection.close()

    def add_order_item(
        self,
        order_id,
        product_id,
        quantity,
        unit_price,
        connection=None
    ):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        subtotal = quantity * unit_price
        try:
            query = """
                INSERT INTO order_items
                (
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(
                query,
                (
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    subtotal
                )
            )
            if should_close:
                connection.commit()

            return True
        finally:
            cursor.close()
            if should_close:
                connection.close()

    def get_orders_by_user(self, user_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    order_id,
                    user_id,
                    total_amount,
                    status,
                    created_at,
                    updated_at
                FROM orders
                WHERE user_id = %s
                ORDER BY created_at DESC
            """
            cursor.execute(query, (user_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

    def get_order_by_id(self, order_id, user_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    order_id,
                    user_id,
                    total_amount,
                    status,
                    created_at,
                    updated_at
                FROM orders
                WHERE order_id = %s
                  AND user_id = %s
            """
            cursor.execute(
                query,
                (order_id, user_id)
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            connection.close()

    def get_order_by_id_admin(self, order_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    order_id,
                    user_id,
                    total_amount,
                    status,
                    created_at,
                    updated_at
                FROM orders
                WHERE order_id = %s
            """
            cursor.execute(
                query,
                (order_id,)
            )
            return cursor.fetchone()
        finally:
            cursor.close()
            connection.close()

    def get_order_items(self, order_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    oi.order_item_id,
                    oi.order_id,
                    oi.product_id,
                    p.product_name,
                    oi.quantity,
                    oi.unit_price,
                    (oi.quantity * oi.unit_price) AS subtotal
                FROM order_items oi
                INNER JOIN products p
                    ON oi.product_id = p.product_id
                WHERE oi.order_id = %s
                ORDER BY oi.order_item_id
            """
            cursor.execute(query, (order_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

    def update_order_status(self, order_id, status, connection=None):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        try:
            query = """
                UPDATE orders
                SET status = %s
                WHERE order_id = %s
            """
            cursor.execute(
                query,
                (status, order_id)
            )
            if should_close:
                connection.commit()

            return cursor.rowcount > 0
        finally:
            cursor.close()
            if should_close:
                connection.close()

    def add_status_history(
        self,
        order_id,
        old_status,
        new_status,
        connection=None
    ):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO order_status_history
                (
                    order_id,
                    old_status,
                    new_status
                )
                VALUES (%s, %s, %s)
            """
            cursor.execute(
                query,
                (order_id, old_status, new_status)
            )
            if should_close:
                connection.commit()

            return True
        finally:
            cursor.close()
            if should_close:
                connection.close()