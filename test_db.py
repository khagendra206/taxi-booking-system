from db import connect_db

connection = connect_db()

if connection:
    print("Database is connected!")
    connection.close()
else:
    print("Database is not connected!") 