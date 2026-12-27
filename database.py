import sqlite3

# Connect to database
connection = sqlite3.connect("student_database.db")
cursor = connection.cursor()

# Create Students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    surname TEXT NOT NULL,
    address TEXT NOT NULL
)
""")

# Insert 8 fictional students
students = [
    (1001, "Alex", "Miller", "Berlin"),
    (1002, "Sarah", "Johnson", "Hamburg"),
    (1003, "Daniel", "Smith", "Munich"),
    (1004, "Emma", "Brown", "Cologne"),
    (1005, "Oliver", "Wilson", "Bonn"),
    (1006, "Sophia", "Taylor", "Frankfurt"),
    (1007, "James", "Anderson", "Dresden"),
    (1008, "Mia", "Thomas", "Stuttgart")
]

cursor.executemany("""
INSERT OR IGNORE INTO students
(student_id, first_name, surname, address)
VALUES (?, ?, ?, ?)
""", students)

# Create Examinations table
cursor.execute("""
CREATE TABLE IF NOT EXISTS examinations (
    exam_id INTEGER PRIMARY KEY,
    exam_name TEXT NOT NULL,
    exam_date TEXT NOT NULL
)
""")

# Insert 6 fictional examinations
examinations = [
    (2001, "Introduction to Programming", "2027-01-15"),
    (2002, "Database Systems", "2027-01-20"),
    (2003, "Computer Networks", "2027-01-25"),
    (2004, "Software Engineering", "2027-02-01"),
    (2005, "Cybersecurity", "2027-02-05"),
    (2006, "Artificial Intelligence", "2027-02-10")
]

cursor.executemany("""
INSERT OR IGNORE INTO examinations
(exam_id, exam_name, exam_date)
VALUES (?, ?, ?)
""", examinations)

# Create Registrations table
cursor.execute("""
CREATE TABLE IF NOT EXISTS registrations (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    exam_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'registered',
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (exam_id) REFERENCES examinations(exam_id),
    UNIQUE (student_id, exam_id)
)
""")
# Insert fictional examination registrations
registrations = [
    (1001, 2001, "registered"),
    (1001, 2002, "registered"),
    (1002, 2001, "registered"),
    (1002, 2003, "registered"),
    (1003, 2002, "registered"),
    (1003, 2004, "registered"),
    (1004, 2003, "registered"),
    (1005, 2001, "registered"),
    (1006, 2005, "registered"),
    (1007, 2006, "registered")
]

cursor.executemany("""
INSERT OR IGNORE INTO registrations
(student_id, exam_id, status)
VALUES (?, ?, ?)
""", registrations)

# Create Grades table
cursor.execute("""
CREATE TABLE IF NOT EXISTS grades (
    grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    exam_id INTEGER NOT NULL,
    grade REAL NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (exam_id) REFERENCES examinations(exam_id),
    UNIQUE (student_id, exam_id)
)
""")
# Insert fictional examination grades
grades = [
    (1001, 2001, 1.7),
    (1002, 2001, 2.0),
    (1003, 2002, 1.3),
    (1004, 2003, 2.3),
    (1005, 2001, 1.7)
]

cursor.executemany("""
INSERT OR IGNORE INTO grades
(student_id, exam_id, grade)
VALUES (?, ?, ?)
""", grades)

# Save changes
connection.commit()
connection.close()

print("8 fictional students added successfully!")

# Display all students
connection = sqlite3.connect("student_database.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM students")

all_students = cursor.fetchall()

print("\nStudents in our database:")

for student in all_students:
    print(student)
# Display all examinations
cursor.execute("SELECT * FROM examinations")

all_examinations = cursor.fetchall()

print("\nExaminations in our database:")

for exam in all_examinations:
    print(exam)

# Display all registrations
cursor.execute("SELECT * FROM registrations")

all_registrations = cursor.fetchall()

print("\nRegistrations in our database:")

for registration in all_registrations:
    print(registration)

# Display all grades
cursor.execute("SELECT * FROM grades")

all_grades = cursor.fetchall()

print("\nGrades in our database:")

for grade in all_grades:
    print(grade)


connection.close()