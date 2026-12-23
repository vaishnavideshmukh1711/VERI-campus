import tkinter as tk

root = tk.Tk()
root.title("Veri Campus")
root.geometry("600x400")
root.configure(bg="#EAF2F8")

def open_dashboard():
    dashboard = tk.Toplevel(root)
    dashboard.title("Admin Dashboard")
    dashboard.geometry("600x400")
    dashboard.configure(bg="#EAF2F8")

    tk.Label(
        dashboard,
        text="ADMIN DASHBOARD",
        font=("Arial", 24, "bold"),
        bg="#EAF2F8",
        fg="#1A5276"
    ).pack(pady=30)

    tk.Button(
        dashboard,
        text="STUDENT VERIFICATION",
        width=25
    ).pack(pady=10)

    tk.Button(
        dashboard,
        text="STUDENT RECORDS",
        width=25
    ).pack(pady=10)

    tk.Button(
        dashboard,
        text="LOGOUT",
        width=25,
        command=dashboard.destroy
    ).pack(pady=20)
def open_login():
    login_window = tk.Toplevel(root)
    login_window.title("Admin Login")
    login_window.geometry("400x300")
    login_window.configure(bg="#EAF2F8")

    tk.Label(
        login_window,
        text="ADMIN LOGIN",
        font=("Arial", 22, "bold"),
        bg="#EAF2F8",
        fg="#1A5276"
    ).pack(pady=25)

    tk.Label(login_window, text="Username").pack()
    username = tk.Entry(login_window)
    username.pack(pady=5)

    tk.Label(login_window, text="Password").pack()
    password = tk.Entry(login_window, show="*")
    password.pack(pady=5)

    def check_login():
        if username.get() == "admin" and password.get() == "1234":
            print("LOGIN SUCCESSFUL")
            open_dashboard()
            login_window.destroy()
        else:
            print("INVALID USERNAME OR PASSWORD")

    tk.Button(
        login_window,
        text="LOGIN",
        command=check_login
    ).pack(pady=15)


title = tk.Label(
    root,
    text="VERI CAMPUS",
    font=("Arial", 28, "bold"),
    bg="#EAF2F8",
    fg="#1A5276"
)
title.pack(pady=40)

subtitle = tk.Label(
    root,
    text="Student Identity Verification System",
    font=("Arial", 14),
    bg="#EAF2F8"
)
subtitle.pack(pady=10)

welcome = tk.Label(
    root,
    text="Welcome to Veri Campus!",
    font=("Arial", 18, "bold"),
    bg="#EAF2F8",
    fg="#2874A6"
)
welcome.pack(pady=30)

start_button = tk.Button(
    root,
    text="START",
    font=("Arial", 14, "bold"),
    bg="#2874A6",
    fg="white",
    width=15,
    command=open_login
)
start_button.pack(pady=10)

root.mainloop()