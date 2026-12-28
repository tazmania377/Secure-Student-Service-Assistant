import sqlite3
import pytest
import student_services

def read_registrations(database_path):

    with sqlite3.connect(database_path) as connection:

        return connection.execute(
            """
            SELECT student_id, exam_id, status
            FROM registrations
            ORDER BY student_id, exam_id
            """
        ).fetchall()
    

def test_register_new_exam(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.register_exam(
        alex_session, 2006
    )

    assert result == "Successfully registered for the examination."

    registrations = read_registrations(prepared_database)

    assert registrations == [
        (1001, 2001, "registered"),
        (1001, 2002, "deregistered"),
        (1001, 2006, "registered"),
        (1002, 2006, "registered")
    ]


def test_reregister_exam(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.register_exam(
        alex_session, 2002
    )

    assert result == "Successfully registered for the examination."

    registrations = read_registrations(prepared_database)

    assert registrations == [
        (1001, 2001, "registered"),
        (1001, 2002, "registered"),
        (1002, 2006, "registered")
    ]


@pytest.mark.parametrize(
    "exam_id, expected_message",
    [
        (
            2006,
            "You are already registered for this examination."
        ),
        (
            2002,
            "You have already completed this examination."
        ),
        (
            9999,
            "Examination not found."
        )
    ]
)
def test_reject_invalid_registration_requests(
    prepared_database, exam_id, expected_message
):

    sarah_session, _ = student_services.authenticate_student(
        1002, "test456"
    )

    assert sarah_session is not None

    before = read_registrations(prepared_database)

    result = student_services.register_exam(
        sarah_session, exam_id
    )

    assert result == expected_message

    after = read_registrations(prepared_database)

    assert before == after


def test_deregister_only_own_exam(prepared_database):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    registration_result = student_services.register_exam(
        alex_session, 2006
    )

    assert registration_result == (
        "Successfully registered for the examination."
    )

    result = student_services.deregister_exam(
        alex_session, 2006
    )

    assert result == (
        "Successfully deregistered from the examination."
    )

    registrations = read_registrations(prepared_database)

    assert registrations == [
        (1001, 2001, "registered"),
        (1001, 2002, "deregistered"),
        (1001, 2006, "deregistered"),
        (1002, 2006, "registered")
    ]


@pytest.mark.parametrize("exam_id", [2002, 2006])
def test_reject_unnecessary_deregistration(
    prepared_database, exam_id
):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    before = read_registrations(prepared_database)

    result = student_services.deregister_exam(
        alex_session, exam_id
    )

    assert result == (
        "You are not registered for this examination."
    )

    assert read_registrations(prepared_database) == before


@pytest.mark.parametrize(
    "exam_id, expected_message",
    [
        (2001, "You are registered for this examination."),
        (2002, "You are deregistered from this examination."),
        (2006, "You are not registered for this examination.")
    ]
)
def test_check_registration_status(
    prepared_database, exam_id, expected_message
):

    alex_session, _ = student_services.authenticate_student(
        1001, "test123"
    )

    assert alex_session is not None

    result = student_services.check_registration(
        alex_session, exam_id
    )

    assert result == expected_message


def test_list_all_examinations(prepared_database):

    result = student_services.list_examinations()

    assert result == [
        (2001, "Introduction to Programming", "2027-01-15"),
        (2002, "Database Systems", "2027-01-20"),
        (2006, "Artificial Intelligence", "2027-02-10")
    ]