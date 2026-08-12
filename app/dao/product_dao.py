from config.database import get_connection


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

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id
            FROM products
            WHERE is_active = TRUE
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

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                product_id,
                product_name,
                description,
                price,
                stock_quantity,
                category_id
            FROM products
            WHERE product_id = %s
              AND is_active = TRUE
        """

        cursor.execute(query, (product_id,))

        product = cursor.fetchone()

        cursor.close()
        connection.close()

        return product