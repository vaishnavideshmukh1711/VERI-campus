# import sqlite3

# # Connect to database
# conn = sqlite3.connect("student.db")
# cursor = conn.cursor()

# print("===== DELETE STUDENT INFORMATION =====")

# # Enter Registration Number
# reg_no = input("Enter Registration Number to Delete: ")

# # Search student
# cursor.execute(
#     "SELECT * FROM students WHERE roll_no = ?",
#     (reg_no,)
# )

# student = cursor.fetchone()

# if student:

#     print("\nStudent Details Found!")
#     print("Student ID:", student[0])
#     print("Student Name:", student[1])
#     print("Registration Number:", student[2])
#     print("Course:", student[3])
#     print("Barcode:", student[4])

#     confirm = input("\nAre you sure you want to delete? (yes/no): ")

#     if confirm.lower() == "yes":

#         cursor.execute(
#             "DELETE FROM students WHERE roll_no = ?",
#             (reg_no,)
#         )

#         conn.commit()

#         print("\nStudent Deleted Successfully!")

#     else:
#         print("\nDeletion Cancelled!")

# else:
#     print("\nStudent Not Found!")

# conn.close()


import sqlite3

# Connect to database
conn = sqlite3.connect("student.db")
cursor = conn.cursor()

print("===== DELETE STUDENT INFORMATION =====")

# Enter Student ID
student_id = input("Enter Student ID to Delete: ")

# Search student
cursor.execute(
    "SELECT * FROM students WHERE student_id = ?",
    (student_id,)
)

student = cursor.fetchone()

if student:

    print("\nStudent Details Found!")
    print("Student ID:", student[0])
    print("Student Name:", student[1])
    print("Registration Number:", student[2])
    print("Course:", student[3])
    print("Barcode:", student[4])

    confirm = input(
        "\nAre you sure you want to delete? (yes/no): "
    )

    if confirm.lower() == "yes":

        cursor.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )

        conn.commit()

        print("\nStudent Deleted Successfully!")

    else:
        print("\nDeletion Cancelled!")

else:
    print("\nStudent Not Found!")

conn.close()