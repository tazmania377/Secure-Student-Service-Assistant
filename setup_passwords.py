
import sqlite3
from student_services import hash_password

DATABASE = "student_database.db"

# Fictional passwords for our eight students
student_passwords = {
    1001: "AlexSecure2027!",
    1002: "SarahSecure2027!",
    1003: "DanielSecure2027!",
    1004: "EmmaSecure2027!",
    1005: "OliverSecure2027!",
    1006: "SophiaSecure2027!",
    1007: "JamesSecure2027!",
    1008: "MiaSecure2027!"
}

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

# Add password columns if they do not already exist
cursor.execute("PRAGMA table_info(students)")
columns = [column[1] for column in cursor.fetchall()]

if "password_salt" not in columns:
    cursor.execute("""
        ALTER TABLE students
        ADD COLUMN password_salt TEXT
    """)

if "password_hash" not in columns:
    cursor.execute("""
        ALTER TABLE students
        ADD COLUMN password_hash TEXT
    """)

# Create password hashes for students who do not have one yet
for student_id, password in student_passwords.items():

    cursor.execute("""
        SELECT password_hash
        FROM students
        WHERE student_id = ?
    """, (student_id,))

    result = cursor.fetchone()

    if result is None:
        print(f"Student {student_id} not found.")
        continue

    if result[0] is not None:
        print(f"Student {student_id} already has a password.")
        continue

    salt, password_hash = hash_password(password)

    cursor.execute("""
        UPDATE students
        SET password_salt = ?, password_hash = ?
        WHERE student_id = ?
    """, (salt, password_hash, student_id))

connection.commit()
connection.close()

print("Password setup completed successfully!")
