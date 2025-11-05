import mysql.connector
from mysql.connector import Error

def get_connection():
    """
    Returns a new MySQL connection. Edit host/user/password/database as needed.
    """
    return mysql.connector.connect(
        host="localhost",
        user="bank_user",            # change if needed
        password="StrongPasswordHere",
        database="banking_system"
    )