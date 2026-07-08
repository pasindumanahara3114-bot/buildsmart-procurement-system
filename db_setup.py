import mysql.connector
from mysql.connector import Error

def create_database_and_tables():
    """
    This function connects to the local MySQL server and:
    1. Creates the database 'buildsmart_procurement' if it does not exist.
    2. Connects directly to the database.
    3. Creates the required tables (projects, material_requests, suppliers, quotations, purchase_orders, users).
    4. Inserts sample data to make testing easier.
    """
    
    # Step 1: Connect to MySQL server (without specifying database yet, since we need to create it first)
    print("Connecting to MySQL server...")
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Step 2: Create the database
            print("Creating database 'buildsmart_procurement' if it doesn't exist...")
            cursor.execute("CREATE DATABASE IF NOT EXISTS buildsmart_procurement;")
            
            # Step 3: Switch to our new database
            cursor.execute("USE buildsmart_procurement;")
            print("Switched to database 'buildsmart_procurement'.")
            
            # Step 4: Create tables
            
            # 1. Projects Table
            print("Creating 'projects' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    project_id INT AUTO_INCREMENT PRIMARY KEY,
                    project_name VARCHAR(100) UNIQUE NOT NULL
                );
            """)
            
            # 2. Material Requests Table
            print("Creating 'material_requests' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS material_requests (
                    request_id INT AUTO_INCREMENT PRIMARY KEY,
                    project_name VARCHAR(100) NOT NULL,
                    material_id VARCHAR(50) NOT NULL,
                    material_name VARCHAR(100) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    specification TEXT,
                    unit VARCHAR(20) NOT NULL,
                    quantity INT NOT NULL,
                    required_date DATE NOT NULL,
                    priority VARCHAR(20) NOT NULL,
                    requested_by VARCHAR(100) NOT NULL,
                    remarks TEXT,
                    status VARCHAR(30) DEFAULT 'Pending'
                );
            """)
            
            # 3. Suppliers Table
            print("Creating 'suppliers' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS suppliers (
                    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
                    supplier_name VARCHAR(100) UNIQUE NOT NULL,
                    supplier_type VARCHAR(20) NOT NULL, -- 'Local' or 'Overseas'
                    rating DECIMAL(3,2) DEFAULT 0.0
                );
            """)
            
            # 4. Quotations Table
            print("Creating 'quotations' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quotations (
                    quotation_id INT AUTO_INCREMENT PRIMARY KEY,
                    request_id INT NOT NULL,
                    supplier_name VARCHAR(100) NOT NULL,
                    supplier_type VARCHAR(20) NOT NULL, -- 'Local' or 'Overseas'
                    unit_price DECIMAL(12,2) NOT NULL,
                    quantity INT NOT NULL,
                    delivery_time_days INT NOT NULL,
                    rating DECIMAL(3,2) NOT NULL,
                    shipping_cost DECIMAL(12,2) DEFAULT 0.0,
                    custom_duty DECIMAL(12,2) DEFAULT 0.0,
                    discount DECIMAL(12,2) DEFAULT 0.0,
                    tax DECIMAL(12,2) DEFAULT 0.0,
                    warranty_months INT DEFAULT 0,
                    availability VARCHAR(50) DEFAULT 'In Stock',
                    total_cost DECIMAL(12,2) NOT NULL,
                    FOREIGN KEY (request_id) REFERENCES material_requests(request_id) ON DELETE CASCADE
                );
            """)
            
            # 5. Purchase Orders Table
            print("Creating 'purchase_orders' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS purchase_orders (
                    po_number VARCHAR(50) PRIMARY KEY,
                    po_date DATE NOT NULL,
                    request_id INT NOT NULL,
                    supplier_name VARCHAR(100) NOT NULL,
                    total_amount DECIMAL(12,2) NOT NULL,
                    terms TEXT,
                    status VARCHAR(30) DEFAULT 'Approved',
                    FOREIGN KEY (request_id) REFERENCES material_requests(request_id) ON DELETE CASCADE
                );
            """)
            
            # 6. Users Table (for role system alignment and security)
            print("Creating 'users' table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(50) NOT NULL
                );
            """)
            
            # Step 5: Insert some initial sample construction projects and users
            print("Inserting sample projects...")
            sample_projects = [
                ("Bridge Construction Project A",),
                ("BuildSmart Office HQ",),
                ("Highway Expansion Section 4",)
            ]
            # We use IGNORE so running this script multiple times won't cause duplicate errors
            cursor.executemany("""
                INSERT IGNORE INTO projects (project_name) VALUES (%s)
            """, sample_projects)
            
            # Insert some initial default users
            # Note: For security we will hash passwords later. For setup, we insert placeholders.
            print("Inserting default system users...")
            default_users = [
                ("admin", "hashed_admin_password", "Administrator"),
                ("qs_john", "hashed_qs_password", "Quantity Surveyor"),
                ("procure_lisa", "hashed_procure_password", "Procurement Officer"),
                ("pm_robert", "hashed_pm_password", "Project Manager")
            ]
            cursor.executemany("""
                INSERT IGNORE INTO users (username, password_hash, role) VALUES (%s, %s, %s)
            """, default_users)
            
            # Commit the changes so they are permanently saved in the database
            connection.commit()
            print("Database setup completed successfully!")
            
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        print("\nPlease make sure that:")
        print("1. MySQL Server is running locally on your computer.")
        print("2. The MySQL password for user 'root' is '1234'.")
        
    finally:
        # Step 6: Close the connection
        # It's good practice to close the connection to avoid memory leaks.
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection closed.")

# This triggers the function to run when the script is executed
if __name__ == "__main__":
    create_database_and_tables()
