
import sqlite3

connection = sqlite3.connect("student_database.db")
cursor = connection.cursor()

# Display students
print("\n========== STUDENTS ==========")

cursor.execute("SELECT * FROM students")

for row in cursor.fetchall():
    print(row)


# Display examination registrations
print("\n========== REGISTRATIONS ==========")

cursor.execute("""
    SELECT student_id, exam_id, status
    FROM registrations
""")

for row in cursor.fetchall():
    print(row)


# Display grades
print("\n========== GRADES ==========")

cursor.execute("SELECT * FROM grades")

for row in cursor.fetchall():
    print(row)


connection.close()
