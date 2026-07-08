import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

def insert_test_quotes():
    """
    Creates a sample material request and 3 different quotations
    so we can test the automated comparison matrix and ranking features.
    """
    print("Connecting to local database 'buildsmart_procurement' to seed test quotations...")
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="buildsmart_procurement"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # 1. Fetch the project_id for "Bridge Construction Project A"
            cursor.execute("SELECT project_id FROM projects WHERE project_name = 'Bridge Construction Project A';")
            project_row = cursor.fetchone()
            if not project_row:
                print("Project 'Bridge Construction Project A' not found! Creating it...")
                cursor.execute("INSERT INTO projects (project_name, budget) VALUES ('Bridge Construction Project A', 10000000.00);")
                project_id = cursor.lastrowid
            else:
                project_id = project_row[0]
                
            # 2. Insert the Material Request
            required_date = (datetime.today() + timedelta(days=30)).strftime('%Y-%m-%d')
            cursor.execute("""
                INSERT INTO material_requests 
                (project_id, material_name, category, specification, unit, required_quantity, required_date, priority, requested_by, remarks, status) 
                VALUES (%s, 'High-Tensile Steel Rebar', 'Structural', 'Grade 500 deform bars', 'Tons', 50, %s, 'High', 'QS John', 'Required for main deck slab', 'Pending')
            """, (project_id, required_date))
            
            material_id = cursor.lastrowid
            print(f"Inserted sample Material Request ID: {material_id}")
            
            # 3. Fetch Supplier IDs
            cursor.execute("SELECT supplier_id FROM suppliers WHERE supplier_name = 'Lanka Steel Corp';")
            lanka_steel_id = cursor.fetchone()[0]
            
            cursor.execute("SELECT supplier_id FROM suppliers WHERE supplier_name = 'Apex Hardware Local';")
            apex_id = cursor.fetchone()[0]
            
            cursor.execute("SELECT supplier_id FROM suppliers WHERE supplier_name = 'Global Steel India Ltd';")
            global_steel_id = cursor.fetchone()[0]
            
            # 4. Insert Quotations
            # Quote 1: Lanka Steel Corp (Local)
            # Total Landed Cost = (50 * 180,000) + 10,000 (tax) - 20,000 (discount) = 8,990,000.00
            cursor.execute("""
                INSERT INTO supplier_quotations 
                (material_id, supplier_id, unit_price, delivery_time_days, shipping_cost, custom_duty, discount, tax_amount, total_calculated_cost, warranty_months, availability_status) 
                VALUES (%s, %s, 180000.00, 10, 0.00, 0.00, 20000.00, 10000.00, 8990000.00, 12, 'In Stock')
            """, (material_id, lanka_steel_id))
            
            # Quote 2: Apex Hardware Local (Local - Faster Delivery, Cheaper Unit, Higher Total due to no discount, lower rating)
            # Total Landed Cost = (50 * 182,000) + 5,000 (tax) = 9,105,000.00
            cursor.execute("""
                INSERT INTO supplier_quotations 
                (material_id, supplier_id, unit_price, delivery_time_days, shipping_cost, custom_duty, discount, tax_amount, total_calculated_cost, warranty_months, availability_status) 
                VALUES (%s, %s, 182000.00, 4, 0.00, 0.00, 0.00, 5000.00, 9105000.00, 6, 'In Stock')
            """, (material_id, apex_id))
            
            # Quote 3: Global Steel India Ltd (Overseas - Cheaper Unit, high shipping and duty, slow delivery)
            # Base = 50 * 160,000 = 8,000,000.00
            # Total Landed Cost = 8,000,000 + 400,000 (shipping) + 300,000 (duty) + 50,000 (tax) - 50,000 (discount) = 8,700,000.00
            cursor.execute("""
                INSERT INTO supplier_quotations 
                (material_id, supplier_id, unit_price, delivery_time_days, shipping_cost, custom_duty, discount, tax_amount, total_calculated_cost, warranty_months, availability_status) 
                VALUES (%s, %s, 160000.00, 20, 400000.00, 300000.00, 50000.00, 50000.00, 8700000.00, 24, '2-Week Lead Time')
            """, (material_id, global_steel_id))
            
            connection.commit()
            print("Successfully inserted 3 Competing Supplier Quotations for Comparison Testing!")
            
    except Error as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("Connection closed.")

if __name__ == "__main__":
    insert_test_quotes()
