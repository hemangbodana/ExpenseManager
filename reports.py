from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from typing import List
import os
import sqlite3
from datetime import datetime

def export_transactions_pdf(rows: List[dict], title: str, filename: str):
    os.makedirs('reports', exist_ok=True)
    path = os.path.join('reports', filename)
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    margin = 20*mm
    y = height - margin
    c.setFont('Helvetica-Bold', 14)
    c.drawString(margin, y, title)
    c.setFont('Helvetica', 10)
    y -= 12

    headers = ['Date', 'Account', 'Category', 'Amount', 'Description']
    x_positions = [margin, margin+80, margin+150, margin+250, margin+320]

    # header row
    y -= 10
    for i, h in enumerate(headers):
        c.drawString(x_positions[i], y, h)
    y -= 10
    c.line(margin, y, width - margin, y)
    y -= 10

    for r in rows:
        if y < margin + 40:
            c.showPage()
            y = height - margin
        c.drawString(x_positions[0], y, r['date'])
        c.drawString(x_positions[1], y, r['account'])
        c.drawString(x_positions[2], y, r['category'])
        c.drawRightString(x_positions[3]+40, y, f"{r['amount']:.2f}")
        desc = (r['description'] or '')[:40]
        c.drawString(x_positions[4], y, desc)
        y -= 14

    c.save()
    return path

def generate_report(cursor, start_date=None, end_date=None):
    query = "SELECT date, type, category, amount, description FROM transactions"
    params = []

    if start_date and end_date:
        query += " WHERE date BETWEEN ? AND ?"
        params.extend([start_date, end_date])

    cursor.execute(query, params)
    rows = cursor.fetchall()

    total_credit = sum(r[3] for r in rows if r[1].lower() == "credit")
    total_debit = sum(r[3] for r in rows if r[1].lower() == "debit")
    balance = total_credit - total_debit

    # At the end of your PDF or text report:
    report_text = f"\n--- TOTALS ---\nTotal Credits: ₹{total_credit}\nTotal Debits: ₹{total_debit}\nBalance: ₹{balance}\n"
    return rows, report_text
