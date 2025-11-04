Personal Finance Manager (Beginner Edition)
===========================================

What is this?
-------------
A simple console app to track income and expenses for multiple users.
It uses plain JSON files (in ./data) and the Python standard library only.

How to run
----------
1) Make sure you have Python 3.10+ installed.
2) Open a terminal in this folder.
3) Run:  python main.py
4) Create a user (Register) or Login if you already created one.
5) Use the menu to add income/expenses and see reports.

Files
-----
- main.py           -> The whole app (single file, beginner-friendly)
- data/users.json   -> Created automatically on first run
- data/transactions.json -> Created automatically on first run

Features
--------
- Multi-user login with simple 4-digit PIN
- Add, list, edit, delete transactions
- Dashboard (income, expense, balance)
- Monthly report (YYYY-MM totals)
- Category report (net per category)
- Search/filter by date range/category/amount
- Export your transactions to CSV

Notes
-----
- Amounts are handled with Decimal (safer for money than float).
- PINs are stored in plain text (for learning only). Do NOT use in real apps.
- Everything is intentionally simple and readable for beginners.
