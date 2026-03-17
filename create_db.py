import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Items table
cursor.execute("""
CREATE TABLE IF NOT EXISTS items(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
shelf TEXT,
qr_data TEXT,
status TEXT
)
""")

# NEW movement history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS history(
id INTEGER PRIMARY KEY AUTOINCREMENT,
item_name TEXT,
action TEXT,
time TEXT
)
""")

conn.commit()
conn.close()

print("Database created successfully")