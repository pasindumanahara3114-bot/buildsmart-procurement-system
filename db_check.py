import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="buildsmart_procurement"
    )
    cursor = connection.cursor()
    cursor.execute("SHOW TABLES;")
    tables = [t[0] for t in cursor.fetchall()]
    print("Tables found:", tables)
    
    for table in tables:
        print(f"\n=====================================")
        print(f"Table: {table}")
        print(f"=====================================")
        try:
            cursor.execute(f"SHOW CREATE TABLE {table};")
            create_stmt = cursor.fetchone()
            print(create_stmt[1])
        except Exception as ex:
            print(f"Could not read schema for {table}: {ex}")
            
except Exception as e:
    print("Error:", e)
finally:
    if 'connection' in locals() and connection.is_connected():
        cursor.close()
        connection.close()
