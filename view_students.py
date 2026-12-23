import sqlite3

# Connect to database
conn = sqlite3.connect("student.db")
cursor = conn.cursor()

# Get student information
cursor.execute("SELECT * FROM students")

data = cursor.fetchall()

print("\n===== STUDENT DETAILS =====")

if data:
    for student in data:
        print("-------------------------")
        print("Student ID:", student[0])
        print("Student Name:", student[1])
        print("Registration Number:", student[2])
        print("Course:", student[3])
        print("Barcode:", student[4])
else:
    print("No student records found.")

conn.close()
