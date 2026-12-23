import csv

students = {}

with open("students.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        students[row["student_id"]] = row["student_name"]

print("WELCOME TO VERI CAMPUS")
print("Student Identity Verification System")

student_id = input("Enter Student ID: ")

if student_id in students:
    print("VALID STUDENT")
    print("Student Name:", students[student_id])
else:
    print("INVALID STUDENT")