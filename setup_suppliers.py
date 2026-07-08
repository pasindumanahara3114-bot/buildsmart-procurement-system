import mysql.connector
from mysql.connector import Error

def setup_sample_suppliers():
    """
    Inserts sample suppliers (Local and Overseas) into the database suppliers table
    if they do not already exist.
    """
    print("Connecting to local database 'buildsmart_procurement' to add suppliers...")
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="buildsmart_procurement"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Sample supplier data to insert
            # Name, Type, Contact, Email, Phone, Rating, Compliance
            suppliers_data = [
                ("Lanka Steel Corp", "Local", "Mr. Silva", "silva@lankasteel.lk", "+94711122333", 4.5, "Approved"),
                ("Tokyo Cement Distr", "Local", "Mrs. Perera", "sales@tokyocement.lk", "+94777444555", 4.8, "Approved"),
                ("Global Steel India Ltd", "Overseas", "Mr. Sharma", "sharma@globalsteel.in", "+919876543210", 4.2, "Approved"),
                ("SinoHydro Materials", "Overseas", "Ms. Wang", "wang@sinohydro.cn", "+861012345678", 3.9, "Approved"),
                ("Apex Hardware Local", "Local", "Mr. Fernando", "fernando@apex.lk", "+94722334455", 3.2, "Approved"),
                ("Blacklisted Supplier Co", "Local", "Mr. Rogue", "rogue@scam.lk", "+94700000000", 1.5, "Blacklisted")
            ]
            
            print("Inserting sample suppliers...")
            for name, stype, contact, email, phone, rating, compliance in suppliers_data:
                sql = """
                    INSERT IGNORE INTO suppliers 
                    (supplier_name, supplier_type, contact_person, email, phone, global_rating, compliance_status) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (name, stype, contact, email, phone, rating, compliance))
                
            connection.commit()
            print("Suppliers populated successfully!")
            
    except Error as e:
        print(f"Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("Connection closed.")

if __name__ == "__main__":
    setup_sample_suppliers()
