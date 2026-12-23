import sqlite3

# Connect to database
conn = sqlite3.connect("student.db")

# Create cursor
cursor = conn.cursor()

# Create student table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    name TEXT,
    roll_no TEXT,
    department TEXT,
    barcode TEXT UNIQUE
)
""")

# Create entry records table
cursor.execute("""
CREATE TABLE IF NOT EXISTS entry_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    entry_date TEXT,
    entry_time TEXT,
    status TEXT
)
""")

conn.commit()

print("Student Database Created Successfully!")

conn.close()

import sqlite3

conn = sqlite3.connect("student.db")
cursor = conn.cursor()

cursor.execute("""
ALTER TABLE students
ADD COLUMN photo TEXT
""")

conn.commit()
conn.close()

print("Photo column added successfully!")