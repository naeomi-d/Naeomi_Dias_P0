from config.database import get_connection


class CategoryDAO:

    def add_category(self, category):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            INSERT INTO categories
            (
                category_name,
                description
            )
            VALUES (%s, %s)
        """

        values = (
            category.category_name,
            category.description
        )

        cursor.execute(query, values)
        connection.commit()

        category_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return category_id

    def get_all_categories(self):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                category_id,
                category_name,
                description,
                is_active,
                created_at
            FROM categories
            WHERE is_active = TRUE
            ORDER BY category_id
        """

        cursor.execute(query)

        categories = cursor.fetchall()

        cursor.close()
        connection.close()

        return categories

    def get_category_by_id(self, category_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                category_id,
                category_name,
                description,
                is_active,
                created_at
            FROM categories
            WHERE category_id = %s
              AND is_active = TRUE
        """

        cursor.execute(query, (category_id,))

        category = cursor.fetchone()

        cursor.close()
        connection.close()

        return category

    def update_category(self, category):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE categories
            SET
                category_name = %s,
                description = %s
            WHERE category_id = %s
              AND is_active = TRUE
        """

        values = (
            category.category_name,
            category.description,
            category.category_id
        )

        cursor.execute(query, values)
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def deactivate_category(self, category_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE categories
            SET is_active = FALSE
            WHERE category_id = %s
              AND is_active = TRUE
        """

        cursor.execute(query, (category_id,))
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0

    def get_category_by_id_any_status(self, category_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                category_id,
                category_name,
                description,
                is_active,
                created_at
            FROM categories
            WHERE category_id = %s
        """

        cursor.execute(query, (category_id,))

        category = cursor.fetchone()

        cursor.close()
        connection.close()

        return category

    def reactivate_category(self, category_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()

        query = """
            UPDATE categories
            SET is_active = TRUE
            WHERE category_id = %s
              AND is_active = FALSE
        """

        cursor.execute(query, (category_id,))
        connection.commit()

        affected_rows = cursor.rowcount

        cursor.close()
        connection.close()

        return affected_rows > 0