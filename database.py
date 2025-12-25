import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional

DB_PATH = 'data/expense.db'

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    import os
    os.makedirs('data', exist_ok=True)
    conn = get_conn()
    c = conn.cursor()

    # users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')

    # transactions table
    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account TEXT NOT NULL, -- 'cash' or 'bank'
        category TEXT NOT NULL, -- 'expense' or 'income'
        amount REAL NOT NULL,
        date TEXT NOT NULL, -- YYYY-MM-DD
        description TEXT
    )''')

    # balances table with single row (id=1)
    c.execute('''CREATE TABLE IF NOT EXISTS balances (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        cash_balance REAL DEFAULT 0,
        bank_balance REAL DEFAULT 0
    )''')

    # ensure a balances row exists
    c.execute('SELECT COUNT(*) as cnt FROM balances')
    if c.fetchone()['cnt'] == 0:
        c.execute('INSERT INTO balances(id, cash_balance, bank_balance) VALUES (1, 0, 0)')

    # create an admin user if none exist
    c.execute('SELECT COUNT(*) as cnt FROM users')
    if c.fetchone()['cnt'] == 0:
        c.execute('INSERT INTO users(username, password) VALUES (?, ?)', ('admin', 'admin'))

    conn.commit()
    conn.close()

# Authentication
def check_credentials(username: str, password: str) -> bool:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username=? AND password=?', (username, password))
    res = c.fetchone()
    conn.close()
    return res is not None

def create_user(username: str, password: str) -> bool:
    try:
        conn = get_conn()
        c = conn.cursor()
        c.execute('INSERT INTO users(username, password) VALUES (?, ?)', (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

# Transactions & balances

def add_transaction(account: str, category: str, amount: float, date: str, description: Optional[str]):
    # account: 'cash' or 'bank'
    # category: 'expense' or 'income'
    conn = get_conn()
    c = conn.cursor()
    c.execute('INSERT INTO transactions(account, category, amount, date, description) VALUES (?, ?, ?, ?, ?)',
              (account, category, amount, date, description))

    # update balances automatically
    if account.lower() == 'cash':
        if category.lower() == 'expense':
            c.execute('UPDATE balances SET cash_balance = cash_balance - ? WHERE id = 1', (amount,))
        else:
            c.execute('UPDATE balances SET cash_balance = cash_balance + ? WHERE id = 1', (amount,))
    elif account.lower() == 'bank':
        if category.lower() == 'expense':
            c.execute('UPDATE balances SET bank_balance = bank_balance - ? WHERE id = 1', (amount,))
        else:
            c.execute('UPDATE balances SET bank_balance = bank_balance + ? WHERE id = 1', (amount,))

    conn.commit()
    conn.close()

def get_balances() -> Tuple[float, float]:
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT cash_balance, bank_balance FROM balances WHERE id = 1')
    row = c.fetchone()
    conn.close()
    return (row['cash_balance'], row['bank_balance'])

def get_transactions(start_date: Optional[str]=None, end_date: Optional[str]=None) -> List[sqlite3.Row]:
    conn = get_conn()
    c = conn.cursor()
    if start_date and end_date:
        c.execute('SELECT * FROM transactions WHERE date BETWEEN ? AND ? ORDER BY date DESC', (start_date, end_date))
    elif start_date:
        c.execute('SELECT * FROM transactions WHERE date >= ? ORDER BY date DESC', (start_date,))
    elif end_date:
        c.execute('SELECT * FROM transactions WHERE date <= ? ORDER BY date DESC', (end_date,))
    else:
        c.execute('SELECT * FROM transactions ORDER BY date DESC')
    rows = c.fetchall()
    conn.close()
    return rows

def get_monthly_summary(year: int, month: int):
    # returns (income, expense, savings) for that month (savings = income - expense)
    start = f"{year:04d}-{month:02d}-01"
    # compute end date as approximate by next month - 1 day (simple):
    if month == 12:
        end = f"{year+1:04d}-01-01"
    else:
        end = f"{year:04d}-{month+1:02d}-01"
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT SUM(amount) as total_income FROM transactions WHERE category='income' AND date >= ? AND date < ?", (start, end))
    income = c.fetchone()['total_income'] or 0.0
    c.execute("SELECT SUM(amount) as total_exp FROM transactions WHERE category='expense' AND date >= ? AND date < ?", (start, end))
    expense = c.fetchone()['total_exp'] or 0.0
    conn.close()
    return income, expense, (income - expense)