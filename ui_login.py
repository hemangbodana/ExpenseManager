import tkinter as tk
from tkinter import messagebox
import database

class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title('Login')
        self.geometry('320x160')
        self.resizable(False, False)

        tk.Label(self, text='User ID').grid(row=0, column=0, padx=8, pady=8, sticky='e')
        tk.Label(self, text='Password').grid(row=1, column=0, padx=8, pady=8, sticky='e')
        self.entry_user = tk.Entry(self)
        self.entry_pass = tk.Entry(self, show='*')
        self.entry_user.grid(row=0, column=1, padx=8, pady=8)
        self.entry_pass.grid(row=1, column=1, padx=8, pady=8)

        tk.Button(self, text='Login', width=10, command=self.attempt_login).grid(row=2, column=1, pady=8, sticky='e')
        tk.Button(self, text='Register', width=10, command=self.register).grid(row=2, column=0, pady=8, sticky='w')

    def attempt_login(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()
        if not user or not pwd:
            messagebox.showerror('Error', 'Please enter credentials')
            return
        if database.check_credentials(user, pwd):
            messagebox.showinfo('Success', 'Login successful')
            self.on_success(user)
            self.destroy()
        else:
            messagebox.showerror('Error', 'Invalid credentials')

    def register(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()
        if not user or not pwd:
            messagebox.showerror('Error', 'Please enter details to register')
            return
        ok = database.create_user(user, pwd)
        if ok:
            messagebox.showinfo('Registered', 'User registered — now login')
        else:
            messagebox.showerror('Error', 'Username already exists')
