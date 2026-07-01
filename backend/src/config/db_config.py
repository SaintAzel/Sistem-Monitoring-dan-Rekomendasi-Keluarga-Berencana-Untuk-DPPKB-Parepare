import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Bebymaya25",
        database="smartkb_db"
    )
    return connection
