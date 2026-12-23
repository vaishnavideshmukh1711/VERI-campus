# import sqlite3

# conn = sqlite3.connect("student.db")
# cursor = conn.cursor()

# # Add new columns if they do not already exist
# columns = [
#     ("first_name", "TEXT"),
#     ("father_name", "TEXT"),
#     ("surname", "TEXT"),
#     ("photo_path", "TEXT")
# ]

# cursor.execute("PRAGMA table_info(students)")
# existing_columns = [column[1] for column in cursor.fetchall()]

# for column_name, data_type in columns:
#     if column_name not in existing_columns:
#         cursor.execute(
#             f"ALTER TABLE students ADD COLUMN {column_name} {data_type}"
#         )

# conn.commit()
# conn.close()

# print("Database Updated Successfully!")




import sqlite3

conn = sqlite3.connect("student.db")
cursor = conn.cursor()

columns_to_remove = [
    "first_name",
    "father_name",
    "middle_name",
    "surname"
]

cursor.execute("PRAGMA table_info(students)")
existing_columns = [column[1] for column in cursor.fetchall()]

for column in columns_to_remove:
    if column in existing_columns:
        cursor.execute(f"ALTER TABLE students DROP COLUMN {column}")
        print(column, "removed successfully!")

conn.commit()
conn.close()

print("Database updated successfully!")