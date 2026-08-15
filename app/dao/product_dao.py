from config.database import get_connection
from app.models.product import Product

class ProductDAO:

    def add_product(self, product):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            INSERT INTO products
            (
                product_name,
                description,
                price,
                stock_quantity,
                category_id
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            product.product_name,
            product.description,
            product.price,
            product.stock_quantity,
            product.category_id
        )

        cursor.execute(query, values)
        connection.commit()

        product_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return product_id

    def get_all_products(self):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id,
                is_active,
                created_at,
                updated_at
            FROM products
            WHERE is_active = TRUE
            ORDER BY product_id
        """

        cursor.execute(query)

        rows = cursor.fetchall()

        products = []

        for row in rows:
            product = Product(
                product_id=row[0],
                product_name=row[1],
                description=row[2],
                price=row[3],
                stock_quantity=row[4],
                category_id=row[5],
                is_active=row[6],
                created_at=row[7],
                updated_at=row[8]
            )

            products.append(product)

        cursor.close()
        connection.close()

        return products
    def get_all_products_for_admin(self):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id,
                is_active
            FROM products
            ORDER BY product_id
        """

        cursor.execute(query)

        products = cursor.fetchall()

        cursor.close()
        connection.close()

        return products
    
    def get_product_by_id(self, product_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id,
                is_active,
                created_at,
                updated_at
            FROM products
            WHERE product_id = %s
            AND is_active = TRUE
        """

        cursor.execute(query, (product_id,))

        row = cursor.fetchone()

        cursor.close()
        connection.close()

        if row is None:
            return None

        return Product(
            product_id=row[0],
            product_name=row[1],
            description=row[2],
            price=row[3],
            stock_quantity=row[4],
            category_id=row[5],
            is_active=row[6],
            created_at=row[7],
            updated_at=row[8]
        )

    def get_product_by_id_any_status(self, product_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id,
                is_active,
                created_at,
                updated_at
            FROM products
            WHERE product_id = %s
        """

        cursor.execute(query, (product_id,))

        product = cursor.fetchone()

        cursor.close()
        connection.close()

        return product

    def update_product(self, product):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE products
            SET
                product_name = %s,
                description = %s,
                price = %s,
                stock_quantity = %s,
                category_id = %s
            WHERE product_id = %s
              AND is_active = TRUE
        """

        values = (
            product.product_name,
            product.description,
            product.price,
            product.stock_quantity,
            product.category_id,
            product.product_id
        )

        cursor.execute(query, values)
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def deactivate_product(self, product_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE products
            SET is_active = FALSE
            WHERE product_id = %s
              AND is_active = TRUE
        """

        cursor.execute(query, (product_id,))
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def reactivate_product(self, product_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE products
            SET is_active = TRUE
            WHERE product_id = %s
            AND is_active = FALSE
        """

        cursor.execute(query, (product_id,))
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def update_stock(self, product_id, stock_quantity, connection=None):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        try:
            query = """
                UPDATE products
                SET stock_quantity = %s
                WHERE product_id = %s
                AND is_active = TRUE
            """

            cursor.execute(
                query,
                (stock_quantity, product_id)
            )

            if should_close:
                connection.commit()

            return cursor.rowcount > 0
        finally:
            cursor.close()
            if should_close:
                connection.close()

    def restore_stock(self, product_id, quantity, connection=None):
        should_close = False
        if connection is None:
            connection = get_connection()
            should_close = True

        if connection is None:
            return False

        cursor = connection.cursor()
        try:
            query = """
                UPDATE products
                SET stock_quantity = stock_quantity + %s
                WHERE product_id = %s
            """

            cursor.execute(
                query,
                (quantity, product_id)
            )

            if should_close:
                connection.commit()

            return cursor.rowcount > 0
        finally:
            cursor.close()
            if should_close:
                connection.close()

    def search_and_filter_products(
        self,
        keyword=None,
        category_id=None,
        min_price=None,
        max_price=None,
        page=1,
        page_size=5,
        is_admin=False
    ):
        connection = get_connection()
        if connection is None:
            return []

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    p.product_id,
                    p.product_name,
                    p.description,
                    p.price,
                    p.stock_quantity,
                    p.category_id,
                    p.is_active,
                    c.category_name
                FROM products p
                LEFT JOIN categories c
                    ON p.category_id = c.category_id
                WHERE 1=1
            """
            params = []

            if not is_admin:
                query += " AND p.is_active = TRUE"

            if keyword:
                query += " AND (p.product_name LIKE %s OR p.description LIKE %s)"
                search_term = f"%{keyword}%"
                params.extend([search_term, search_term])

            if category_id is not None:
                query += " AND p.category_id = %s"
                params.append(category_id)

            if min_price is not None:
                query += " AND p.price >= %s"
                params.append(min_price)

            if max_price is not None:
                query += " AND p.price <= %s"
                params.append(max_price)

            query += " ORDER BY p.product_id ASC LIMIT %s OFFSET %s"
            offset = max(0, (page - 1) * page_size)
            params.extend([page_size, offset])

            cursor.execute(query, tuple(params))
            return cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

    def count_products(
        self,
        keyword=None,
        category_id=None,
        min_price=None,
        max_price=None,
        is_admin=False
    ):
        connection = get_connection()
        if connection is None:
            return 0

        cursor = connection.cursor()
        try:
            query = """
                SELECT COUNT(*)
                FROM products p
                WHERE 1=1
            """
            params = []

            if not is_admin:
                query += " AND p.is_active = TRUE"

            if keyword:
                query += " AND (p.product_name LIKE %s OR p.description LIKE %s)"
                search_term = f"%{keyword}%"
                params.extend([search_term, search_term])

            if category_id is not None:
                query += " AND p.category_id = %s"
                params.append(category_id)

            if min_price is not None:
                query += " AND p.price >= %s"
                params.append(min_price)

            if max_price is not None:
                query += " AND p.price <= %s"
                params.append(max_price)

            cursor.execute(query, tuple(params))
            row = cursor.fetchone()
            return row[0] if row else 0
        finally:
            cursor.close()
            connection.close()