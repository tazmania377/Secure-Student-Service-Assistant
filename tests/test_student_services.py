import sqlite3
import pytest
import student_services

def test_check_own_grade(prepared_database):

    alex_session, student = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.check_grade(
        alex_session, 2001
    )

    assert result == "Your grade is: 1.7"

def test_grade_isolation_between_students(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    sarah_session, _ = student_services.authenticate_student(
        1002, "test456"
    )

    assert alex_session is not None
    assert sarah_session is not None

    alex_result = student_services.check_grade(
        alex_session, 2001
    )

    sarah_result = student_services.check_grade(
        sarah_session, 2001
    )

    assert alex_result == "Your grade is: 1.7"
    assert sarah_result == "Your grade is: 2.0"

def test_check_grade_not_available(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.check_grade(
        alex_session, 2002
    )

    assert result == "No grade is available for this examination."


def test_list_only_my_grades(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.list_my_grades(
        alex_session
    )

    assert "Introduction to Programming: 1.7" in result
    assert "Introduction to Programming: 2.0" not in result
    assert "Database Systems" not in result


def test_change_address_updates_only_own_address(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.change_address(
        alex_session, "Essen"
    )

    assert result is True

    with sqlite3.connect(prepared_database) as connection:

        addresses = connection.execute(
            """
            SELECT student_id, address
            FROM students
            ORDER BY student_id
            """
        ).fetchall()

    assert addresses == [
        (1001, "Essen"),
        (1002, "Hamburg")
    ]

    assert student_services.check_address(alex_session) == (
        "Your current address is: Essen"
    )


def test_change_surname_updates_only_own_surname(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.change_surname(
        alex_session, "Morgan"
    )

    assert result is True

    with sqlite3.connect(prepared_database) as connection:

        surnames = connection.execute(
            """
            SELECT student_id, surname
            FROM students
            ORDER BY student_id
            """
        ).fetchall()

    assert surnames == [
        (1001, "Morgan"),
        (1002, "Williams")
    ]

    assert student_services.get_my_name(alex_session) == (
        "Your name is Alex Morgan."
    )


@pytest.mark.parametrize(
    "invalid_address",
    ["", "   ", "A" * 201, "Berlin\nGermany", 123]
)
def test_reject_invalid_address(
    prepared_database, invalid_address
):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.change_address(
        alex_session, invalid_address
    )

    assert result is False

    with sqlite3.connect(prepared_database) as connection:

        addresses = connection.execute(
            """
            SELECT student_id, address
            FROM students
            ORDER BY student_id
            """
        ).fetchall()

    assert addresses == [
        (1001, "Berlin"),
        (1002, "Hamburg")
    ]


@pytest.mark.parametrize(
    "invalid_surname",
    ["", "   ", "Williams123", "A" * 61, 123]
)
def test_reject_invalid_surname(
    prepared_database, invalid_surname
):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.change_surname(
        alex_session, invalid_surname
    )

    assert result is False

    with sqlite3.connect(prepared_database) as connection:

        surnames = connection.execute(
            """
            SELECT student_id, surname
            FROM students
            ORDER BY student_id
            """
        ).fetchall()

    assert surnames == [
        (1001, "Williams"),
        (1002, "Williams")
    ]