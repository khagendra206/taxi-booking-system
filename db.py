
import mysql.connector
from mysql.connector import Error

def connect_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="admin",
            database="taxi_booking"
        )

        if connection.is_connected():
            print("MySQL connection successful!")
            return connection

    except Error as e:
        print("Connection Error:", e)
        return None
