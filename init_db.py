import pymysql
import os

def init_db():
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='sudha9820@',
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS mediconnect")
        connection.commit()
        print("Database 'mediconnect' created or already exists.")
    except Exception as e:
        print(f"Error creating database: {e}")
    finally:
        connection.close()

if __name__ == '__main__':
    init_db()
