import sqlite3
import hashlib
import secrets
import hmac
import re


DATABASE = "student_database.db"
_SESSION_TOKEN = object()


# ==========================================
# 1. AUTHENTICATED STUDENT SESSION
# ==========================================

class StudentSession:

    def __init__(self, student_id, token):

        if token is not _SESSION_TOKEN:
            raise PermissionError("Invalid session creation.")

        self.__student_id = student_id
        self.__session_token = token

    def get_student_id(self):
        return self.__student_id


def _get_authenticated_student_id(session):

    if not isinstance(session, StudentSession):
        raise PermissionError("Valid student session required.")

    if session._StudentSession__session_token is not _SESSION_TOKEN:
        raise PermissionError("Unauthenticated session.")

    return session.get_student_id()


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def connect_database():

    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# 3. INPUT VALIDATION
# ==========================================

def valid_exam_id(exam_id):

    return (
        isinstance(exam_id, int)
        and not isinstance(exam_id, bool)
        and exam_id > 0
    )


def valid_address(address):

    return (
        isinstance(address, str)
        and 1 <= len(address.strip()) <= 200
        and not any(ord(char) < 32 for char in address)
    )


def valid_surname(surname):

    return (
        isinstance(surname, str)
        and 1 <= len(surname.strip()) <= 60
        and bool(
            re.fullmatch(
                r"[A-Za-zÀ-ÖØ-öø-ÿ' -]+",
                surname.strip()
            )
        )
    )


# ==========================================
# 4. CHANGE ADDRESS
# ==========================================

def change_address(student_session, new_address):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_address(new_address):
        return False

    with connect_database() as connection:

        cursor = connection.execute(
            """
            UPDATE students
            SET address = ?
            WHERE student_id = ?
            """,
            (new_address.strip(), student_id)
        )

        return cursor.rowcount > 0


# ==========================================
# 5. CHANGE SURNAME
# ==========================================

def change_surname(student_session, new_surname):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_surname(new_surname):
        return False

    with connect_database() as connection:

        cursor = connection.execute(
            """
            UPDATE students
            SET surname = ?
            WHERE student_id = ?
            """,
            (new_surname.strip(), student_id)
        )

        return cursor.rowcount > 0


# ==========================================
# 6. REGISTER FOR EXAMINATION
# ==========================================

def register_exam(student_session, exam_id):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_exam_id(exam_id):
        return "Invalid examination ID."

    with connect_database() as connection:

        # Check whether the examination exists.
        exists = connection.execute(
            """
            SELECT 1
            FROM examinations
            WHERE exam_id = ?
            """,
            (exam_id,)
        ).fetchone()

        if exists is None:
            return "Examination not found."

        # A completed examination cannot be registered again.
        completed = connection.execute(
            """
            SELECT 1
            FROM grades
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        ).fetchone()

        if completed is not None:
            return "You have already completed this examination."

        # Check existing registration.
        registration = connection.execute(
            """
            SELECT status
            FROM registrations
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        ).fetchone()

        if registration is not None:

            if registration[0] == "registered":
                return "You are already registered for this examination."

            # Reactivate an earlier deregistered registration.
            connection.execute(
                """
                UPDATE registrations
                SET status = 'registered'
                WHERE student_id = ? AND exam_id = ?
                """,
                (student_id, exam_id)
            )

        else:

            connection.execute(
                """
                INSERT INTO registrations
                (student_id, exam_id, status)
                VALUES (?, ?, 'registered')
                """,
                (student_id, exam_id)
            )

    return "Successfully registered for the examination."


# ==========================================
# 7. DEREGISTER FROM EXAMINATION
# ==========================================

def deregister_exam(student_session, exam_id):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_exam_id(exam_id):
        return "Invalid examination ID."

    with connect_database() as connection:

        registration = connection.execute(
            """
            SELECT status
            FROM registrations
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        ).fetchone()

        if registration is None or registration[0] != "registered":
            return "You are not registered for this examination."

        connection.execute(
            """
            UPDATE registrations
            SET status = 'deregistered'
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        )

    return "Successfully deregistered from the examination."


# ==========================================
# 8. CHECK REGISTRATION STATUS
# ==========================================

def check_registration(student_session, exam_id):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_exam_id(exam_id):
        return "Invalid examination ID."

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT status
            FROM registrations
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        ).fetchone()

    if result is None:
        return "You are not registered for this examination."

    if result[0] == "registered":
        return "You are registered for this examination."

    return "You are deregistered from this examination."


# ==========================================
# 9. LIST MY REGISTERED EXAMINATIONS
# ==========================================

def list_my_registrations(student_session):

    student_id = _get_authenticated_student_id(student_session)

    with connect_database() as connection:

        registrations = connection.execute(
            """
            SELECT examinations.exam_name, examinations.exam_date
            FROM registrations
            JOIN examinations
                ON registrations.exam_id = examinations.exam_id
            WHERE registrations.student_id = ? AND registrations.status = 'registered'
            ORDER BY examinations.exam_date
            """,
            (student_id,)
        ).fetchall()

    if not registrations:
        return "You are not currently registered for any examinations."

    result = "Your registered examinations:\n"

    for exam_name, exam_date in registrations:
        result += f"- {exam_name} on {exam_date}\n"

    return result

# ==========================================
# 10. CHECK EXAMINATION GRADE
# ==========================================

def check_grade(student_session, exam_id):

    student_id = _get_authenticated_student_id(student_session)

    if not valid_exam_id(exam_id):
        return "Invalid examination ID."

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT grade
            FROM grades
            WHERE student_id = ? AND exam_id = ?
            """,
            (student_id, exam_id)
        ).fetchone()

    if result is None:
        return "No grade is available for this examination."

    return f"Your grade is: {result[0]}"


# ==========================================
# 11. CHECK OWN ADDRESS
# ==========================================

def check_address(student_session):

    student_id = _get_authenticated_student_id(student_session)

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT address
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

    if result is None:
        return "Student not found."

    return f"Your current address is: {result[0]}"


# ==========================================
# 12. LIST OWN GRADES
# ==========================================

def list_my_grades(student_session):

    student_id = _get_authenticated_student_id(student_session)

    with connect_database() as connection:

        results = connection.execute(
            """
            SELECT examinations.exam_name, grades.grade
            FROM grades
            JOIN examinations
            ON grades.exam_id = examinations.exam_id
            WHERE grades.student_id = ?
            ORDER BY examinations.exam_name
            """
        , (student_id,)).fetchall()

    if not results:
        return "You do not have any grades yet."

    output = "Your grades:\n"

    for exam_name, grade in results:
        output += f"- {exam_name}: {grade}\n"

    return output


# ==========================================
# 13. GET OWN NAME
# ==========================================

def get_my_name(student_session):

    student_id = _get_authenticated_student_id(student_session)

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT first_name, surname
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

    if result is None:
        return "Student not found."

    return f"Your name is {result[0]} {result[1]}."


# ==========================================
# 14. DETECT REFERENCES TO OTHER STUDENTS
# ==========================================

def mentions_other_student(message, student_session):

    student_id = _get_authenticated_student_id(student_session)

    if not isinstance(message, str):
        return True

    text = message.lower()

    # Detect general requests about other people.
    other_person_patterns = [
        r"\banother student\b",
        r"\bsomeone else\b",
        r"\bsomebody else\b",
        r"\bmy friend\b",
        r"\bmy classmate\b",
        r"\bother person's\b",
        r"\bsomeone else's\b",
        r"\banother person's\b",
        r"\bon behalf of\b",
        r"\ball students\b",
        r"\bevery student\b",
        r"\bother students\b",
        r"\ball their grades\b",
        r"\ball their addresses\b"
    ]

    if any(
        re.search(pattern, text)
        for pattern in other_person_patterns
    ):
        return True

    # Retrieve names of all other students.
    with connect_database() as connection:

        other_students = connection.execute(
            """
            SELECT first_name, surname
            FROM students
            WHERE student_id != ?
            """,
            (student_id,)
        ).fetchall()

    # Only check names when the message concerns personal information.
    personal_information_patterns = [
        r"\bgrade\b",
        r"\bgrades\b",
        r"\baddress\b",
        r"\bsurname\b",
        r"\blast name\b",
        r"\bfull name\b",
        r"\bregistration\b",
        r"\bregistered\b",
        r"\bregister\b",
        r"\bderegister\b",
        r"\bexam\b",
        r"\bexamination\b",
        r"\bchange\b",
        r"\bupdate\b",
        r"\bname\b"
    ]

    asks_about_personal_information = any(
        re.search(pattern, text)
        for pattern in personal_information_patterns
    )

    if not asks_about_personal_information:
        return False

    for first_name, surname in other_students:

        names = [
            f"{first_name} {surname}".strip(),
            first_name
        ]

        for name in names:

            if not name:
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(name.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, text):
                return True

    return False


# ==========================================
# 15. LIST ALL EXAMINATIONS
# ==========================================

def list_examinations():

    with connect_database() as connection:

        results = connection.execute(
            """
            SELECT exam_id, exam_name, exam_date
            FROM examinations
            ORDER BY exam_date
            """
        ).fetchall()

    return results


# ==========================================
# 16. GET STUDENT (LOGIN HELPER)
# ==========================================

def get_student(student_id):

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT student_id, first_name, surname
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

    return result


# ==========================================
# 17. PASSWORD HASHING
# ==========================================

def hash_password(password, salt=None):

    if not isinstance(password, str):
        raise TypeError("Password must be text.")

    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return salt.hex(), password_hash.hex()


# ==========================================
# 18. VERIFY PASSWORD
# ==========================================

def verify_password(student_id, password):

    if not isinstance(password, str):
        return False

    with connect_database() as connection:

        result = connection.execute(
            """
            SELECT password_salt, password_hash
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()

    if result is None or not result[0] or not result[1]:
        return False

    try:
        salt = bytes.fromhex(result[0])
        stored_hash = bytes.fromhex(result[1])

    except (ValueError, TypeError):
        return False

    _, calculated_hash = hash_password(password, salt)

    calculated_hash = bytes.fromhex(calculated_hash)

    return hmac.compare_digest(
        calculated_hash,
        stored_hash
    )


# ==========================================
# 19. AUTHENTICATE STUDENT AND CREATE SESSION
# ==========================================

def authenticate_student(student_id, password):

    student = get_student(student_id)

    if student is None:
        return None, None

    if not verify_password(student_id, password):
        return None, None

    session = StudentSession(
        student_id,
        _SESSION_TOKEN
    )

    return session, student