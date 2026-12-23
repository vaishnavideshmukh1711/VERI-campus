import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# VERI CAMPUS - Streamlit version
# Uses the same SQLite student table concept as the project.
# ---------------------------------------------------------

st.set_page_config(
    page_title="VERI CAMPUS",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("VERI_CAMPUS_DB", str(APP_DIR / "student.db")))


def get_admin_credentials():
    """Read credentials from Streamlit Secrets or environment variables.

    Demo fallback is provided only to make the first test deployment easy.
    Replace it with Streamlit Secrets before using real student information.
    """
    try:
        username = st.secrets["ADMIN_USERNAME"]
        password = st.secrets["ADMIN_PASSWORD"]
        return str(username), str(password), True
    except Exception:
        username = os.getenv("ADMIN_USERNAME", "admin")
        password = os.getenv("ADMIN_PASSWORD", "admin123")
        return username, password, False


@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def initialize_database():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL,
                department TEXT NOT NULL,
                barcode TEXT UNIQUE,
                photo TEXT
            )
            """
        )

        # Safe migration for older versions of the project's database.
        existing_columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(students)")
        }
        if "photo" not in existing_columns:
            conn.execute("ALTER TABLE students ADD COLUMN photo TEXT")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS entry_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                entry_date TEXT,
                entry_time TEXT,
                status TEXT
            )
            """
        )
        conn.commit()


def fetch_students(search_text=""):
    with get_connection() as conn:
        if search_text.strip():
            pattern = f"%{search_text.strip()}%"
            rows = conn.execute(
                """
                SELECT student_id, name, roll_no, department, barcode
                FROM students
                WHERE CAST(student_id AS TEXT) LIKE ?
                   OR name LIKE ?
                   OR roll_no LIKE ?
                   OR department LIKE ?
                   OR COALESCE(barcode, '') LIKE ?
                ORDER BY student_id
                """,
                (pattern, pattern, pattern, pattern, pattern),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT student_id, name, roll_no, department, barcode
                FROM students
                ORDER BY student_id
                """
            ).fetchall()
    return [dict(row) for row in rows]


def add_student(student_id, name, roll_no, department, barcode):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO students (student_id, name, roll_no, department, barcode)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, name.strip(), roll_no.strip(), department.strip(),
             barcode.strip() or None),
        )
        conn.commit()


def verify_student(student_id_text, barcode_text):
    student = None
    student_id = None

    if student_id_text.strip().isdigit():
        student_id = int(student_id_text.strip())

    with get_connection() as conn:
        if student_id is not None and barcode_text.strip():
            student = conn.execute(
                """
                SELECT student_id, name, roll_no, department, barcode
                FROM students
                WHERE student_id = ? AND barcode = ?
                """,
                (student_id, barcode_text.strip()),
            ).fetchone()
        elif student_id is not None:
            student = conn.execute(
                """
                SELECT student_id, name, roll_no, department, barcode
                FROM students WHERE student_id = ?
                """,
                (student_id,),
            ).fetchone()
        elif barcode_text.strip():
            student = conn.execute(
                """
                SELECT student_id, name, roll_no, department, barcode
                FROM students WHERE barcode = ?
                """,
                (barcode_text.strip(),),
            ).fetchone()

        now = datetime.now()
        status = "Verified" if student else "Not Found"
        conn.execute(
            """
            INSERT INTO entry_records (student_id, entry_date, entry_time, status)
            VALUES (?, ?, ?, ?)
            """,
            (
                student["student_id"] if student else student_id,
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S"),
                status,
            ),
        )
        conn.commit()

    return dict(student) if student else None


def delete_student(student_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM students WHERE student_id = ?", (student_id,)
        )
        conn.commit()
        return cursor.rowcount > 0


def login_screen():
    st.markdown(
        "<h1 style='text-align:center;color:#174A6E;'>🎓 VERI CAMPUS</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center;'>Student Verification and Management System</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    left, center, right = st.columns([1, 1.2, 1])
    with center:
        st.subheader("Admin Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            expected_username, expected_password, using_secrets = get_admin_credentials()
            if username == expected_username and password == expected_password:
                st.session_state["authenticated"] = True
                st.session_state["admin_username"] = username
                st.rerun()
            else:
                st.error("Incorrect username or password.")

        _, _, using_secrets = get_admin_credentials()
        if not using_secrets:
            st.warning(
                "Demo login is active: username `admin`, password `admin123`. "
                "Set ADMIN_USERNAME and ADMIN_PASSWORD in Streamlit Secrets "
                "before using real student information."
            )


def dashboard_page():
    students = fetch_students()
    total_students = len(students)

    with get_connection() as conn:
        verified_today = conn.execute(
            """
            SELECT COUNT(*) AS total FROM entry_records
            WHERE status = 'Verified' AND entry_date = ?
            """,
            (datetime.now().strftime("%Y-%m-%d"),),
        ).fetchone()["total"]

    st.title("Admin Dashboard")
    st.caption("Student verification and records overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Registered Students", total_students)
    c2.metric("Verified Today", verified_today)
    c3.metric("Database", "Connected")

    st.subheader("Quick overview")
    if students:
        st.dataframe(pd.DataFrame(students).head(10), use_container_width=True,
                     hide_index=True)
    else:
        st.info("No students registered yet. Open 'Add Student' to create a test record.")


def add_student_page():
    st.title("Add Student")
    st.caption("Register a student in the VERI CAMPUS database.")

    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            student_id = st.number_input(
                "Student ID", min_value=1, step=1, value=1
            )
            name = st.text_input("Student Name")
            roll_no = st.text_input("Registration / Roll Number")
        with col2:
            department = st.text_input("Course / Department")
            barcode = st.text_input("Barcode Number (optional)")
        submitted = st.form_submit_button("Register Student", use_container_width=True)

    if submitted:
        if not name.strip() or not roll_no.strip() or not department.strip():
            st.error("Please fill Student Name, Roll Number and Course / Department.")
        else:
            try:
                add_student(int(student_id), name, roll_no, department, barcode)
                st.success(f"Student '{name}' registered successfully.")
            except sqlite3.IntegrityError:
                st.error("This Student ID or Barcode already exists.")
            except sqlite3.Error as exc:
                st.error(f"Database error: {exc}")


def records_page():
    st.title("Student Records")
    query = st.text_input(
        "Search students",
        placeholder="Search by ID, name, roll number, department or barcode",
    )
    records = fetch_students(query)

    st.write(f"**Records found: {len(records)}**")
    if records:
        st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    else:
        st.info("No matching student records found.")

    st.divider()
    st.subheader("Delete a student")
    if records:
        options = {
            f'{row["student_id"]} — {row["name"]} ({row["roll_no"]})':
                row["student_id"]
            for row in records
        }
        with st.form("delete_student_form"):
            selected_label = st.selectbox("Select student", list(options.keys()))
            confirm = st.checkbox("I confirm that I want to delete this student.")
            submitted = st.form_submit_button("Delete Student")
        if submitted:
            if not confirm:
                st.warning("Please tick the confirmation checkbox.")
            elif delete_student(options[selected_label]):
                st.success("Student record deleted.")
                st.rerun()
            else:
                st.error("Student record was not found.")
    else:
        st.caption("There are no records available to delete.")


def verification_page():
    st.title("Student Verification")
    st.caption("Verify a registered student using Student ID, Barcode, or both.")

    with st.form("verification_form"):
        student_id_text = st.text_input("Student ID", placeholder="e.g. 1001")
        barcode_text = st.text_input("Barcode Number", placeholder="Optional if Student ID is entered")
        submitted = st.form_submit_button("Verify Student", use_container_width=True)

    if submitted:
        if not student_id_text.strip() and not barcode_text.strip():
            st.warning("Enter a Student ID or Barcode Number.")
        else:
            student = verify_student(student_id_text, barcode_text)
            if student:
                st.success("Student Verified Successfully!")
                st.write("### Student Details")
                st.write(f"**Name:** {student['name']}")
                st.write(f"**Student ID:** {student['student_id']}")
                st.write(f"**Roll Number:** {student['roll_no']}")
                st.write(f"**Department:** {student['department']}")
                st.write(f"**Barcode:** {student['barcode'] or 'Not provided'}")
            else:
                st.error("Student not found. Please check the entered details.")


def verification_logs_page():
    st.title("Verification History")
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, student_id, entry_date, entry_time, status
            FROM entry_records ORDER BY id DESC LIMIT 200
            """
        ).fetchall()

    if rows:
        st.dataframe(pd.DataFrame([dict(row) for row in rows]),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No verification attempts recorded yet.")


def main():
    initialize_database()

    if not st.session_state.get("authenticated", False):
        login_screen()
        return

    with st.sidebar:
        st.title("🎓 VERI CAMPUS")
        st.caption(f"Logged in as {st.session_state.get('admin_username', 'Admin')}")
        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Add Student",
                "Student Records",
                "Student Verification",
                "Verification History",
            ],
        )
        st.divider()
        if st.button("Logout", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state.pop("admin_username", None)
            st.rerun()

    if page == "Dashboard":
        dashboard_page()
    elif page == "Add Student":
        add_student_page()
    elif page == "Student Records":
        records_page()
    elif page == "Student Verification":
        verification_page()
    elif page == "Verification History":
        verification_logs_page()


if __name__ == "__main__":
    try:
        main()
    except sqlite3.Error as exc:
        st.error(f"Could not open the student database: {exc}")
        st.info("Check database permissions and the VERI_CAMPUS_DB setting.")
