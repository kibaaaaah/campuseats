# setup_db.py
# Run this ONCE to create the database file + tables + some starting data.
# Run command: python3 setup_db.py
 
import sqlite3
 
# connect() creates the file "campuseats.db" if it doesn't exist yet
conn = sqlite3.connect('campuseats.db')
cursor = conn.cursor()
 
# ---------- USERS TABLE ----------
# Storing password as plain text on purpose (weak practice -> mention in report)
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    password TEXT NOT NULL
)
''')
# ---------- MENU TABLE ----------
cursor.execute('''
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    price INTEGER NOT NULL,
    description TEXT
)
''')

# ---------- ORDERS TABLE ----------
# user_id links order to whoever placed it
cursor.execute('''
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    item_name TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT NOT NULL
)
''')

# ---------- REVIEWS TABLE ----------
cursor.execute('''
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    review_text TEXT NOT NULL
)
''')

# ---------- SAMPLE DATA ----------
# Two fake users so you can demo IDOR (log in as one, peek at other's order)
cursor.execute("INSERT INTO users (name, password) VALUES ('alice', 'alice123')")
cursor.execute("INSERT INTO users (name, password) VALUES ('bob', 'bob123')")

# Some menu items
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Falafel', 30, 'Fried chickpea balls')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Chicken Roll', 60, 'Rolled paratha with chicken')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Cutlet', 20, 'Fried veg/meat patty')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Samosa', 15, 'Fried pastry snack')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Tea', 10, 'Hot tea')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Coffee', 15, 'Hot coffee')")
cursor.execute("INSERT INTO menu (item_name, price, description) VALUES ('Lime', 15, 'Lime juice')")

cursor.execute("INSERT INTO orders (user_id, item_name, address, phone) VALUES (1, 'Chicken Roll', 'Hostel Block A, Room 12', '9999911111')")

conn.commit()
conn.close()

print("Database created successfully! File: campuseats.db")
