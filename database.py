
import mysql.connector

def get_db_connection():
    db = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="jayasree0908",
        database="ims"
    )
    return db

