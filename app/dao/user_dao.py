from config.database import get_connection


class UserDAO:

    def create_user(self, user):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO users
                (
                    name,
                    email,
                    password_hash,
                    role,
                    is_active
                )
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                user.name,
                user.email,
                user.password_hash,
                user.role,
                user.is_active
            )

            cursor.execute(query, values)
            connection.commit()

            return cursor.lastrowid
        finally:
            cursor.close()
            connection.close()

    def get_user_by_email(self, email):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    user_id,
                    name,
                    email,
                    password_hash,
                    role,
                    is_active,
                    created_at,
                    updated_at
                FROM users
                WHERE email = %s
            """

            cursor.execute(query, (email,))
            return cursor.fetchone()
        finally:
            cursor.close()
            connection.close()

    def get_user_by_id(self, user_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = connection.cursor(dictionary=True)
        try:
            query = """
                SELECT
                    user_id,
                    name,
                    email,
                    role,
                    is_active,
                    created_at,
                    updated_at
                FROM users
                WHERE user_id = %s
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchone()
        finally:
            cursor.close()
            connection.close()