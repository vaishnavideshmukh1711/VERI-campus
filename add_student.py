import sqlite3

# Connect to database
conn = sqlite3.connect("student.db")
cursor = conn.cursor()

print("===== STUDENT REGISTRATION =====")

# Enter ID card information
student_id = int(input("Enter Student ID: "))
name = input("Enter Student Name: ")
reg_no = input("Enter Registration Number: ")
course = input("Enter Course/Degree: ")
barcode = input("Enter Barcode Number: ")

try:
    cursor.execute("""
        INSERT INTO students
        (student_id, name, roll_no, department, barcode)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, name, reg_no, course, barcode))

    conn.commit()

    print("\nStudent Registered Successfully!")

except sqlite3.IntegrityError:
    print("\nStudent ID or Barcode Already Exists!")

conn.close() 