import tkinter as tk
from tkinter import ttk, messagebox
import database
import reports
from datetime import datetime

class Dashboard(tk.Frame):
    def __init__(self, master, username):
        super().__init__(master)
        self.master = master
        self.username = username
        self.pack(fill='both', expand=True)
        self.create_widgets()
        self.refresh_balances()
        self.refresh_transactions()

    def create_widgets(self):
        top = tk.Frame(self)
        top.pack(fill='x', padx=8, pady=8)
        tk.Label(top, text=f'Logged in as: {self.username}').pack(side='left')

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill='x', padx=8)

        tk.Button(btn_frame, text='Add Transaction', command=self.open_add).pack(side='left')
        tk.Button(btn_frame, text='Refresh', command=self.refresh_transactions).pack(side='left')
        tk.Button(btn_frame, text='Export Report (All)', command=self.export_all).pack(side='left')
        tk.Button(btn_frame, text='Custom Date Report', command=self.custom_date_report).pack(side='left')
        tk.Button(btn_frame, text='Monthly Savings', command=self.monthly_savings).pack(side='left')
       
        bal_frame = tk.Frame(self)
        bal_frame.pack(fill='x', padx=8, pady=8)
        tk.Label(bal_frame, text='Cash Balance:').grid(row=0, column=0, sticky='w')
        self.lbl_cash = tk.Label(bal_frame, text='0.00')
        self.lbl_cash.grid(row=0, column=1, sticky='w')
        tk.Label(bal_frame, text='Bank Balance:').grid(row=0, column=2, sticky='w', padx=(20,0))
        self.lbl_bank = tk.Label(bal_frame, text='0.00')
        self.lbl_bank.grid(row=0, column=3, sticky='w')

        # Transactions table
        cols = ('date', 'account', 'category', 'amount', 'description')
        self.tree = ttk.Treeview(self, columns=cols, show='headings', height=12)
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=120)
        self.tree.pack(fill='both', expand=True, padx=8, pady=8)

    def refresh_balances(self):
        cash, bank = database.get_balances()
        self.lbl_cash.config(text=f"{cash:.2f}")
        self.lbl_bank.config(text=f"{bank:.2f}")

    def refresh_transactions(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = database.get_transactions()
        for r in rows:
            self.tree.insert('', 'end', values=(r['date'], r['account'], r['category'], f"{r['amount']:.2f}", r['description'] or ''))
        self.refresh_balances()

    def open_add(self):
        AddTransactionWindow(self.master, on_save=self.on_added)

    def on_added(self):
        self.refresh_transactions()

    def export_all(self):
        rows = database.get_transactions()
        rows_list = [dict(r) for r in rows]
        path = reports.export_transactions_pdf(rows_list, 'All Transactions', 'all_transactions.pdf')
        messagebox.showinfo('Exported', f'Report saved to: {path}')

    def custom_date_report(self):
        CustomDateWindow(self.master)

    def monthly_savings(self):
        MonthlyWindow(self.master)

# Add Transaction window
class AddTransactionWindow(tk.Toplevel):
    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.title('Add Transaction')
        self.geometry('380x260')
        tk.Label(self, text='Account (cash/bank)').grid(row=0, column=0, padx=8, pady=8, sticky='e')
        tk.Label(self, text='Category (expense/income)').grid(row=1, column=0, padx=8, pady=8, sticky='e')
        tk.Label(self, text='Amount').grid(row=2, column=0, padx=8, pady=8, sticky='e')
        tk.Label(self, text='Date (YYYY-MM-DD)').grid(row=3, column=0, padx=8, pady=8, sticky='e')
        tk.Label(self, text='Description').grid(row=4, column=0, padx=8, pady=8, sticky='e')

        self.e_account = tk.Entry(self)
        self.e_category = tk.Entry(self)
        self.e_amount = tk.Entry(self)
        self.e_date = tk.Entry(self)
        self.e_desc = tk.Entry(self)

        self.e_account.grid(row=0, column=1, padx=8, pady=8)
        self.e_category.grid(row=1, column=1, padx=8, pady=8)
        self.e_amount.grid(row=2, column=1, padx=8, pady=8)
        self.e_date.grid(row=3, column=1, padx=8, pady=8)
        self.e_desc.grid(row=4, column=1, padx=8, pady=8)

        tk.Button(self, text='Save', command=self.save).grid(row=5, column=1, pady=12, sticky='e')

    def save(self):
        account = self.e_account.get().strip().lower()
        category = self.e_category.get().strip().lower()
        try:
            amount = float(self.e_amount.get().strip())
        except Exception:
            messagebox.showerror('Error', 'Enter a valid amount')
            return
        date = self.e_date.get().strip()
        desc = self.e_desc.get().strip()
        # minimal validation
        if account not in ('cash', 'bank'):
            messagebox.showerror('Error', "Account must be 'cash' or 'bank'")
            return
        if category not in ('expense', 'income'):
            messagebox.showerror('Error', "Category must be 'expense' or 'income'")
            return
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except Exception:
            messagebox.showerror('Error', 'Date must be YYYY-MM-DD')
            return
        database.add_transaction(account, category, amount, date, desc)
        messagebox.showinfo('Saved', 'Transaction saved and balances updated')
        if self.on_save:
            self.on_save()
        self.destroy()

# Custom Date Report Window
class CustomDateWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title('Custom Date Report')
        self.geometry('360x160')
        tk.Label(self, text='Start Date (YYYY-MM-DD)').grid(row=0, column=0, padx=8, pady=8)
        tk.Label(self, text='End Date (YYYY-MM-DD)').grid(row=1, column=0, padx=8, pady=8)
        self.e_start = tk.Entry(self)
        self.e_end = tk.Entry(self)
        self.e_start.grid(row=0, column=1, padx=8, pady=8)
        self.e_end.grid(row=1, column=1, padx=8, pady=8)
        tk.Button(self, text='Generate', command=self.generate).grid(row=2, column=1, pady=8)

    def generate(self):
        s = self.e_start.get().strip()
        e = self.e_end.get().strip()
        try:
            datetime.strptime(s, '%Y-%m-%d')
            datetime.strptime(e, '%Y-%m-%d')
        except Exception:
            messagebox.showerror('Error', 'Dates must be YYYY-MM-DD')
            return
        rows = database.get_transactions(s, e)
        rows_list = [dict(r) for r in rows]
        path = reports.export_transactions_pdf(rows_list, f'Report {s} to {e}', f'report_{s}_to_{e}.pdf')
        messagebox.showinfo('Exported', f'Report saved to: {path}')
        self.destroy()

# Monthly savings window
class MonthlyWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title('Monthly Savings')
        self.geometry('320x180')
        tk.Label(self, text='Year (YYYY)').grid(row=0, column=0, padx=8, pady=8)
        tk.Label(self, text='Month (1-12)').grid(row=1, column=0, padx=8, pady=8)
        self.e_year = tk.Entry(self)
        self.e_month = tk.Entry(self)
        self.e_year.grid(row=0, column=1, padx=8, pady=8)
        self.e_month.grid(row=1, column=1, padx=8, pady=8)
        tk.Button(self, text='Show', command=self.show).grid(row=2, column=1, pady=8)
      
    def show(self):
        try:
            year = int(self.e_year.get().strip())
            month = int(self.e_month.get().strip())
            if not (1 <= month <= 12):
                raise ValueError()
        except Exception:
            messagebox.showerror('Error', 'Enter valid year and month')
            return
        income, expense, savings = database.get_monthly_summary(year, month)
        messagebox.showinfo('Monthly Summary', f'Income: {income:.2f}\nExpense: {expense:.2f}\nSavings: {savings:.2f}')
        self.destroy()
