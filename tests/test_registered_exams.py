import pytest
import student_services
import chatbot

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
