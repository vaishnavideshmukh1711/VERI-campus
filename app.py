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
