import mysql.connector
from mysql.connector import Error


def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="ecommerce_app",
            password="naeomi123",
            database="ecommerce_db"
        )

        return connection

    except Error as e:
        print(f"Database connection failed: {e}")
        return None