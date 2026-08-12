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