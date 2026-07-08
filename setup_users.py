import mysql.connector
from mysql.connector import Error
import hashlib

def hash_password(password):
    """
    Hashes a password using SHA-256 algorithm.
    This scrambles the password so it cannot be read as plain text in the database.
    """
    return hashlib.sha256(password.encode()).hexdigest()

def setup_users_table():
    """
    Connects to the database and creates the 'users' table,
    then populates it with default roles and hashed passwords.
    """
    print("Connecting to local MySQL database 'buildsmart_procurement'...")
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="buildsmart_procurement"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create users table
            print("Creating 'users' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(64) NOT NULL,
                    role VARCHAR(50) NOT NULL
                );
            """)
            
            # Define default users and their roles
            # Role mapping: Administrator, Quantity Surveyor, Procurement Officer, Project Manager, Supplier
            users_data = [
                ("admin", "admin123", "Administrator"),
                ("qs_john", "qs123", "Quantity Surveyor"),
                ("procure_lisa", "procure123", "Procurement Officer"),
                ("pm_robert", "pm123", "Project Manager"),
                ("supplier_steel", "steel123", "Supplier")
            ]
            
            print("Inserting default users with hashed passwords...")
            for username, plain_password, role in users_data:
                hashed = hash_password(plain_password)
                
                # Using a parameterized query to prevent SQL Injection
                sql = "INSERT IGNORE INTO users (username, password_hash, role) VALUES (%s, %s, %s)"
                val = (username, hashed, role)
                cursor.execute(sql, val)
                
            connection.commit()
            print("Users database table populated successfully!")
            
    except Error as e:
        print(f"Error while setting up database users: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("Database connection closed.")

if __name__ == "__main__":
    setup_users_table()
