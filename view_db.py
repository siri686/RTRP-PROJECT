import sqlite3

# Connect to the SQLite database
conn = sqlite3.connect("flood_assessment.db")
cursor = conn.cursor()

# Show all tables in the database
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables:", cursor.fetchall())

# Fetch data from the FloodReport table
cursor.execute("SELECT * FROM FloodReport;")
rows = cursor.fetchall()

# Print each row from the FloodReport table
print("\nFloodReport data:")
for row in rows:
    print(row)

# Fetch data from the Users table
cursor.execute("SELECT * FROM Users;")
user_rows = cursor.fetchall()

# Print each row from the Users table
print("\nUsers data:")
for user in user_rows:
    print(user)

# Close the database connection
conn.close()

