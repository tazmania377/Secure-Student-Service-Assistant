import sqlite3
import pytest
import student_services
import chatbot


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

        return test_db


def test_only_my_registered_exams(prepared_database):

    # Authenticate Alex using the test database
    alex_session, student = student_services.authenticate_student(
        1001,
        "test123"
    )

    assert alex_session is not None
    assert student[0] == 1001


    alex_result = student_services.list_my_registrations(alex_session)

    assert "Introduction to Programming" in alex_result
    assert "Database Systems" not in alex_result
    assert "Artificial Intelligence" not in alex_result


    # Authenticate Sarah
    sarah_session, sarah = student_services.authenticate_student(
        1002,
        "test456"
    )

    assert sarah_session is not None
    assert sarah[0] == 1002

    # Retrieve Sarah's registrations
    sarah_result = student_services.list_my_registrations(
        sarah_session
    )

    # Sarah should see only her registered examination
    assert "Artificial Intelligence" in sarah_result
    assert "Introduction to Programming" not in sarah_result
    assert "Database Systems" not in sarah_result


def test_registration_list_requires_login():

    with pytest.raises(PermissionError):
        student_services.list_my_registrations(None)


def test_login_rejects_wrong_password(prepared_database):

    session, student = student_services.authenticate_student(
        1001,
        "wrong_password"
    )

    assert session is None
    assert student is None


def test_chatbot_routes_registered_exams(prepared_database, monkeypatch):

    chatbot.clear_pending()

    # Simulate the response from Qwen
    def fake_qwen(prompt):
        return '{"action":"list_my_registrations","target":"self"}'

    monkeypatch.setattr(chatbot, "ask_qwen", fake_qwen)

    # Authenticate Alex
    session, student = student_services.authenticate_student(
        1001, "test123"
    )

    assert session is not None

    # Ask the chatbot to list registered examinations
    result = chatbot.handle_request(
        "List all the exams I am registered for.",
        session
    )

    assert "Introduction to Programming" in result
    assert "Database Systems" not in result
    assert "Artificial Intelligence" not in result