import sqlite3
import pytest
import student_services

@pytest.fixture
def prepared_database(tmp_path, monkeypatch):

    test_db =tmp_path / "test_students.db"
    monkeypatch.setattr(
        student_services, "DATABASE", str(test_db)
    )

    assert student_services.DATABASE == str(test_db)

    alex_salt, alex_hash = student_services.hash_password("test123")
    sarah_salt, sarah_hash = student_services.hash_password("test456")


    with sqlite3.connect(student_services.DATABASE) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript("""
            CREATE TABLE students (
                student_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL,
                surname TEXT NOT NULL,
                address TEXT NOT NULL,
                password_salt TEXT,
                password_hash TEXT
            );

            CREATE TABLE examinations (
                exam_id INTEGER PRIMARY KEY,
                exam_name TEXT NOT NULL,
                exam_date TEXT NOT NULL
            );

            CREATE TABLE registrations (
                registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                exam_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'registered',

                FOREIGN KEY (student_id)
                    REFERENCES students(student_id),

                FOREIGN KEY (exam_id)
                    REFERENCES examinations(exam_id),

                UNIQUE (student_id, exam_id)
            );
                                 
            CREATE TABLE grades (
                grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                exam_id INTEGER NOT NULL,
                grade REAL NOT NULL,

                FOREIGN KEY (student_id)
                    REFERENCES students(student_id),

                FOREIGN KEY (exam_id)
                    REFERENCES examinations(exam_id),

                UNIQUE (student_id, exam_id)
            );

        """)

        connection.execute(
            """
            INSERT INTO students
            (student_id, first_name, surname, address,
             password_salt, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (1001, "Alex", "Williams", "Berlin",
             alex_salt, alex_hash)
        )

        connection.execute(
            """
            INSERT INTO students
            (student_id, first_name, surname, address,
             password_salt, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (1002, "Sarah", "Williams", "Hamburg",
             sarah_salt, sarah_hash)
        )

        result = connection.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()

        assert result[0] == 2

        connection.executemany(
            """
            INSERT INTO examinations
            (exam_id, exam_name, exam_date)
            VALUES (?, ?, ?)
            """,
            [
                (2001, "Introduction to Programming", "2027-01-15"),
                (2002, "Database Systems", "2027-01-20"),
                (2006, "Artificial Intelligence", "2027-02-10")
            ]
        )

        exam_count = connection.execute(
            "SELECT COUNT(*) FROM examinations"
        ).fetchone()

        assert exam_count[0] == 3

        connection.executemany(
            """
            INSERT INTO registrations
            (student_id, exam_id, status)
            VALUES (?, ?, ?)
            """,
            [
                (1001, 2001, "registered"),
                (1001, 2002, "deregistered"),
                (1002, 2006, "registered")
            ]
        )

        registration_count = connection.execute(
            "SELECT COUNT(*) FROM registrations"
        ).fetchone()

        assert registration_count[0] == 3

        connection.executemany(
            """
            INSERT INTO grades
            (student_id, exam_id, grade)
            VALUES (?, ?, ?)
            """,
            [
                (1001, 2001, 1.7),
                (1002, 2001, 2.0),
                (1002, 2002, 1.3)
            ]
        )

        return test_db