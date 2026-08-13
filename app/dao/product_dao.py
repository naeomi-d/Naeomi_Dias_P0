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