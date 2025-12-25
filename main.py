import tkinter as tk
from ui_login import LoginWindow
from ui_dashboard import Dashboard
import database

def start_app():
    database.init_db()
    root = tk.Tk()
    root.title('Expense Manager')
    root.geometry('760x520')

    # Start with a modal login window
    def on_success(username):
        # create dashboard
        dash = Dashboard(root, username)

    login = LoginWindow(root, on_success=on_success)
    root.mainloop()

if __name__ == '__main__':
    start_app()
