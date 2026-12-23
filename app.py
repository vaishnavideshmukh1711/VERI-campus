import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="VERI CAMPUS", page_icon="🎓", layout="wide")

# On Streamlit Cloud this local SQLite file is temporary. Use persistent hosted
# storage before storing real student records.
APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("VERI_CAMPUS_DB", str(APP_DIR / "student.db")))


@contextmanager
def db_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=20)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize_database():
    with db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL,
                department TEXT NOT NULL,
                barcode TEXT UNIQUE,
                photo TEXT,
                photo_data BLOB
            )
        """)
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(students)")}
        if "photo" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN photo TEXT")
        if "photo_data" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN photo_data BLOB")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entry_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                entry_date TEXT NOT NULL,
                entry_time TEXT NOT NULL,
                status TEXT NOT NULL,
                scanned_barcode TEXT
            )
        """)
        log_cols = {row["name"] for row in conn.execute("PRAGMA table_info(entry_records)")}
        if "scanned_barcode" not in log_cols:
            conn.execute("ALTER TABLE entry_records ADD COLUMN scanned_barcode TEXT")


def admin_credentials():
    try:
        return str(st.secrets["ADMIN_USERNAME"]), str(st.secrets["ADMIN_PASSWORD"]), True
    except Exception:
        return os.getenv("ADMIN_USERNAME", "admin"), os.getenv("ADMIN_PASSWORD", "admin123"), False


def add_student(student_id, name, roll_no, department, barcode, photo_bytes):
    with db_connection() as conn:
        conn.execute("""
            INSERT INTO students
            (student_id, name, roll_no, department, barcode, photo_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, name.strip(), roll_no.strip(), department.strip(),
              barcode.strip() or None, photo_bytes))


def search_students(query=""):
    with db_connection() as conn:
        if query.strip():
            p = f"%{query.strip()}%"
            rows = conn.execute("""
                SELECT student_id, name, roll_no, department, barcode, photo_data
                FROM students
                WHERE CAST(student_id AS TEXT) LIKE ? OR name LIKE ?
                   OR roll_no LIKE ? OR department LIKE ? OR COALESCE(barcode,'') LIKE ?
                ORDER BY student_id
            """, (p, p, p, p, p)).fetchall()
        else:
            rows = conn.execute("""
                SELECT student_id, name, roll_no, department, barcode, photo_data
                FROM students ORDER BY student_id
            """).fetchall()
    return [dict(r) for r in rows]


def verify_barcode(barcode):
    scanned = barcode.strip()
    now = datetime.now()
    with db_connection() as conn:
        student = conn.execute("""
            SELECT student_id, name, roll_no, department, barcode, photo_data
            FROM students WHERE barcode = ?
        """, (scanned,)).fetchone() if scanned else None
        conn.execute("""
            INSERT INTO entry_records
            (student_id, entry_date, entry_time, status, scanned_barcode)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student["student_id"] if student else None,
            now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"),
            "Verified" if student else "Not Found", scanned
        ))
    return dict(student) if student else None


def delete_student(student_id):
    with db_connection() as conn:
        cur = conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
        return cur.rowcount > 0


def login_page():
    st.markdown("<h1 style='text-align:center'>🎓 VERI CAMPUS</h1>", unsafe_allow_html=True)
    st.caption("Student Verification and Management System")
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.subheader("Admin Login")
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", use_container_width=True)
        if submit:
            expected_user, expected_pass, _ = admin_credentials()
            if username == expected_user and password == expected_pass:
                st.session_state.authenticated = True
                st.session_state.admin_username = username
                st.rerun()
            st.error("Incorrect username or password.")
        _, _, using_secrets = admin_credentials()
        if not using_secrets:
            st.warning("Demo login: admin / admin123. Configure ADMIN_USERNAME and ADMIN_PASSWORD in Streamlit Secrets before real use.")


def dashboard_page():
    students = search_students()
    with db_connection() as conn:
        count = conn.execute("""
            SELECT COUNT(*) FROM entry_records
            WHERE status='Verified' AND entry_date=?
        """, (datetime.now().strftime("%Y-%m-%d"),)).fetchone()[0]
    st.title("Admin Dashboard")
    a, b, c = st.columns(3)
    a.metric("Registered Students", len(students))
    b.metric("Verified Today", count)
    c.metric("Database", "Connected")
    st.subheader("Recent student records")
    if students:
        st.dataframe(pd.DataFrame([{k: v for k, v in s.items() if k != "photo_data"} for s in students[-10:]]),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No students registered yet.")


def add_student_page():
    st.title("Add Student")
    st.write("Enter student details, assign the unique barcode value, and upload the student's photo.")
    with st.form("add_student", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            sid = st.number_input("Student ID", min_value=1, step=1)
            name = st.text_input("Student Name")
            roll = st.text_input("Roll / Registration Number")
        with right:
            dept = st.text_input("Department")
            barcode = st.text_input("Barcode value (scan or type)")
            photo = st.file_uploader("Student Photo", type=["png", "jpg", "jpeg"])
        submitted = st.form_submit_button("Register Student", use_container_width=True)
    if submitted:
        if not name.strip() or not roll.strip() or not dept.strip() or not barcode.strip():
            st.error("Please enter name, roll number, department, and a unique barcode.")
        else:
            try:
                add_student(int(sid), name, roll, dept, barcode,
                            photo.getvalue() if photo else None)
                st.success("Student registered successfully.")
            except sqlite3.IntegrityError:
                st.error("Student ID or barcode already exists. Use a unique value.")
            except sqlite3.Error as exc:
                st.error(f"Database error: {exc}")


def records_page():
    st.title("Student Records")
    q = st.text_input("Search by ID, name, roll number, department, or barcode")
    records = search_students(q)
    st.write(f"Records found: {len(records)}")
    for rec in records:
        with st.expander(f'{rec["student_id"]} — {rec["name"]} ({rec["roll_no"]})'):
            col1, col2 = st.columns([1, 3])
            with col1:
                if rec.get("photo_data"):
                    st.image(rec["photo_data"], width=140)
                else:
                    st.caption("No photo uploaded")
            with col2:
                st.write(f'**Department:** {rec["department"]}')
                st.write(f'**Barcode:** {rec["barcode"] or "Not assigned"}')
    if records:
        options = {f'{r["student_id"]} — {r["name"]}': r["student_id"] for r in records}
        with st.form("delete_record"):
            chosen = st.selectbox("Select record to delete", list(options))
            confirm = st.checkbox("I confirm deletion")
            delete = st.form_submit_button("Delete Student")
        if delete:
            if confirm and delete_student(options[chosen]):
                st.success("Student deleted.")
                st.rerun()
            else:
                st.warning("Confirm deletion first.")


def verification_page():
    st.title("Student Verification")
    st.info("Connect the USB barcode scanner. Click inside the Barcode Scanner field, scan the student's barcode, then press Enter. Most USB scanners behave like a keyboard and type the barcode followed by Enter.")
    with st.form("scan_form", clear_on_submit=True):
        barcode = st.text_input("Barcode Scanner Input", key="scan_barcode",
                                placeholder="Click here, then scan barcode")
        submitted = st.form_submit_button("Verify Barcode", use_container_width=True)
    if submitted:
        if not barcode.strip():
            st.warning("No barcode received. Click the input field and scan again.")
        else:
            student = verify_barcode(barcode)
            if student:
                st.success("VALID — Student Verified")
                c1, c2 = st.columns([1, 3])
                with c1:
                    if student.get("photo_data"):
                        st.image(student["photo_data"], width=180)
                    else:
                        st.caption("No student photo available")
                with c2:
                    st.subheader(student["name"])
                    st.write(f'**Student ID:** {student["student_id"]}')
                    st.write(f'**Roll Number:** {student["roll_no"]}')
                    st.write(f'**Department:** {student["department"]}')
                    st.write(f'**Barcode:** {student["barcode"]}')
            else:
                st.error("INVALID — Barcode not found in student records.")


def history_page():
    st.title("Verification History")
    with db_connection() as conn:
        rows = conn.execute("""
            SELECT id, student_id, entry_date, entry_time, status, scanned_barcode
            FROM entry_records ORDER BY id DESC LIMIT 300
        """).fetchall()
    if rows:
        st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)
    else:
        st.info("No verification scans recorded yet.")


def main():
    initialize_database()
    if not st.session_state.get("authenticated", False):
        login_page()
        return
    with st.sidebar:
        st.title("🎓 VERI CAMPUS")
        st.caption(f'Logged in as {st.session_state.get("admin_username", "Admin")}')
        page = st.radio("Navigation", [
            "Dashboard", "Add Student", "Student Records",
            "Student Verification", "Verification History"
        ])
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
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
        history_page()


if __name__ == "__main__":
    try:
        main()
    except sqlite3.Error as exc:
        st.error(f"Database error: {exc}")
        st.info("Check database path and permissions.")
