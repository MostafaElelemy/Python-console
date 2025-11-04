#!/usr/bin/env python3
"""
Personal Finance Manager (Beginner Edition)
------------------------------------------
A simple console app to track income and expenses for multiple users.
Data is stored in JSON files under ./data/

Why this is "beginner-friendly":
- One file (main.py) you can read top-to-bottom.
- Clear functions with short docstrings.
- Simple JSON persistence (no databases).
- Safe money math using Decimal (instead of float).
- Minimal, readable menus and validation.
"""

from __future__ import annotations
from decimal import Decimal, InvalidOperation
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
import json, os, csv
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
TXN_FILE = os.path.join(DATA_DIR, "transactions.json")

# -------------------- Models --------------------

@dataclass
class User:
    username: str
    pin: str  # keep it simple for beginners (plain text); don't use for real apps!
    currency: str = "EGP"

@dataclass
class Transaction:
    id: int
    username: str
    kind: str   # "income" or "expense"
    amount: str # stored as string to be JSON-friendly for Decimal
    category: str
    date: str   # YYYY-MM-DD
    note: str = ""

# -------------------- Storage helpers --------------------

def ensure_data_files() -> None:
    """Create data files if they don't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
    if not os.path.exists(TXN_FILE):
        with open(TXN_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)

def load_users() -> List[User]:
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [User(**u) for u in raw]

def save_users(users: List[User]) -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump([asdict(u) for u in users], f, indent=2)

def load_txns() -> List[Transaction]:
    with open(TXN_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return [Transaction(**t) for t in raw]

def save_txns(txns: List[Transaction]) -> None:
    with open(TXN_FILE, "w", encoding="utf-8") as f:
        json.dump([asdict(t) for t in txns], f, indent=2)

# -------------------- Simple auth --------------------

def register() -> Optional[User]:
    """Register a new user with username + 4-digit PIN."""
    users = load_users()
    print("\n=== Register ===")
    username = input("Choose username: ").strip()
    if not username:
        print("Username cannot be empty.")
        return None
    if any(u.username == username for u in users):
        print("Username already exists.")
        return None
    pin = input("Choose a 4-digit PIN: ").strip()
    if not(pin.isdigit() and len(pin) == 4):
        print("PIN must be exactly 4 digits.")
        return None
    currency = input("Preferred currency (default EGP): ").strip() or "EGP"
    user = User(username=username, pin=pin, currency=currency.upper())
    users.append(user)
    save_users(users)
    print(f"User '{username}' created.\n")
    return user

def login() -> Optional[User]:
    """Log in an existing user."""
    users = load_users()
    print("\n=== Login ===")
    username = input("Username: ").strip()
    pin = input("PIN: ").strip()
    for u in users:
        if u.username == username and u.pin == pin:
            print(f"Welcome, {u.username}! Currency: {u.currency}\n")
            return u
    print("Invalid credentials.\n")
    return None

# -------------------- Transactions --------------------

def next_txn_id(txns: List[Transaction]) -> int:
    return (max((t.id for t in txns), default=0) + 1)

def prompt_decimal(prompt: str) -> Optional[Decimal]:
    """Ask for a Decimal amount; return None if invalid."""
    raw = input(prompt).strip()
    try:
        amt = Decimal(raw)
        if amt <= 0:
            raise InvalidOperation
        return amt
    except Exception:
        print("Enter a positive number like 25, 99.50, 12.75")
        return None

def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def add_transaction(current: User) -> None:
    """Add an income or expense for the logged-in user."""
    txns = load_txns()
    print("\n=== Add Transaction ===")
    kind = input("Type (income/expense): ").strip().lower()
    if kind not in ("income", "expense"):
        print("Type must be 'income' or 'expense'.")
        return
    amt = None
    while amt is None:
        amt = prompt_decimal(f"Amount ({current.currency}): ")
    category = input("Category (e.g., Food, Salary, Rent): ").strip() or "General"
    date = input("Date YYYY-MM-DD (Enter for today): ").strip() or today_str()
    note = input("Note (optional): ").strip()
    txn = Transaction(
        id=next_txn_id(txns),
        username=current.username,
        kind=kind,
        amount=str(amt),  # store as string
        category=category.title(),
        date=date,
        note=note
    )
    txns.append(txn)
    save_txns(txns)
    print(f"Saved {kind} of {amt} {current.currency} in '{category}'.\n")

def list_transactions(current: User) -> List[Transaction]:
    """Show all user transactions sorted by date then id."""
    txns = [t for t in load_txns() if t.username == current.username]
    txns.sort(key=lambda t: (t.date, t.id))
    print("\n=== Your Transactions ===")
    if not txns:
        print("No transactions yet.\n")
        return []
    print(f"{'ID':<4} {'Date':<10} {'Type':<8} {'Amount':>10}  {'Category':<12}  Note")
    print("-"*70)
    for t in txns:
        print(f"{t.id:<4} {t.date:<10} {t.kind:<8} {t.amount:>10}  {t.category:<12}  {t.note}")
    print()
    return txns

def edit_transaction(current: User) -> None:
    """Edit a single transaction by ID."""
    txns = [t for t in load_txns() if t.username == current.username]
    if not txns:
        print("Nothing to edit.\n")
        return
    list_transactions(current)
    try:
        tid = int(input("Enter ID to edit: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    all_txns = load_txns()
    for i, t in enumerate(all_txns):
        if t.username == current.username and t.id == tid:
            print("Leave blank to keep current value.")
            kind = input(f"Type ({t.kind}): ").strip().lower() or t.kind
            if kind not in ("income", "expense"):
                print("Type must be 'income' or 'expense'.")
                return
            amount_in = input(f"Amount ({t.amount}): ").strip()
            if amount_in:
                try:
                    amt = Decimal(amount_in)
                    if amt <= 0:
                        raise InvalidOperation
                    t.amount = str(amt)
                except Exception:
                    print("Invalid amount.")
                    return
            category = input(f"Category ({t.category}): ").strip() or t.category
            date = input(f"Date ({t.date}): ").strip() or t.date
            note = input(f"Note ({t.note}): ").strip() or t.note
            t.kind, t.category, t.date, t.note = kind, category, date, note
            all_txns[i] = t
            save_txns(all_txns)
            print("Updated.\n")
            return
    print("ID not found.\n")

def delete_transaction(current: User) -> None:
    """Delete a transaction by ID with confirmation."""
    txns = [t for t in load_txns() if t.username == current.username]
    if not txns:
        print("Nothing to delete.\n")
        return
    list_transactions(current)
    try:
        tid = int(input("Enter ID to delete: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    all_txns = load_txns()
    for t in all_txns:
        if t.username == current.username and t.id == tid:
            confirm = input(f"Delete ID {tid}? (y/N): ").strip().lower()
            if confirm == "y":
                all_txns = [x for x in all_txns if not (x.username==current.username and x.id==tid)]
                save_txns(all_txns)
                print("Deleted.\n")
            else:
                print("Cancelled.\n")
            return
    print("ID not found.\n")

# -------------------- Reports --------------------

def dashboard(current: User) -> None:
    """Show total income, total expenses, and balance."""
    txns = [t for t in load_txns() if t.username == current.username]
    inc = sum(Decimal(t.amount) for t in txns if t.kind == "income")
    exp = sum(Decimal(t.amount) for t in txns if t.kind == "expense")
    bal = inc - exp
    print("\n=== Dashboard ===")
    print(f"Currency: {current.currency}")
    print(f"Total Income : {inc} {current.currency}")
    print(f"Total Expense: {exp} {current.currency}")
    print("-"*28)
    print(f"Balance      : {bal} {current.currency}\n")

def monthly_report(current: User) -> None:
    """Show totals grouped by YYYY-MM for the current user."""
    from collections import defaultdict
    txns = [t for t in load_txns() if t.username == current.username]
    buckets: Dict[str, Dict[str, Decimal]] = defaultdict(lambda: {"income": Decimal(0), "expense": Decimal(0)})
    for t in txns:
        ym = t.date[:7] if len(t.date) >= 7 else "unknown"
        buckets[ym][t.kind] += Decimal(t.amount)
    print("\n=== Monthly Report (YYYY-MM) ===")
    print(f"{'Month':<8} {'Income':>12} {'Expense':>12} {'Balance':>12}")
    print("-"*48)
    for ym in sorted(buckets.keys()):
        inc, exp = buckets[ym]["income"], buckets[ym]["expense"]
        bal = inc - exp
        print(f"{ym:<8} {inc:>12} {exp:>12} {bal:>12}")
    print()

def category_report(current: User) -> None:
    """Show totals by category for the current user."""
    from collections import defaultdict
    txns = [t for t in load_txns() if t.username == current.username]
    cat_totals: Dict[str, Decimal] = defaultdict(Decimal)
    for t in txns:
        mult = Decimal(1) if t.kind == "income" else Decimal(-1)
        cat_totals[t.category] += mult * Decimal(t.amount)
    print("\n=== Category Report (income - expenses) ===")
    print(f"{'Category':<15} {'Net':>12}")
    print("-"*28)
    for cat in sorted(cat_totals.keys()):
        print(f"{cat:<15} {cat_totals[cat]:>12}")
    print()

# -------------------- Search & Export --------------------

def search_filter(current: User) -> None:
    """Filter by date range and/or category and optional amount min/max."""
    txns = [t for t in load_txns() if t.username == current.username]
    start = input("Start date YYYY-MM-DD (Enter to skip): ").strip()
    end = input("End date YYYY-MM-DD (Enter to skip): ").strip()
    category = input("Category (Enter to skip): ").strip().title()
    min_amt = input("Min amount (Enter to skip): ").strip()
    max_amt = input("Max amount (Enter to skip): ").strip()

    def in_range(t: Transaction) -> bool:
        if start and t.date < start: 
            return False
        if end and t.date > end:
            return False
        if category and t.category != category:
            return False
        try:
            amt = Decimal(t.amount)
        except Exception:
            return False
        if min_amt:
            try:
                if amt < Decimal(min_amt): 
                    return False
            except Exception:
                pass
        if max_amt:
            try:
                if amt > Decimal(max_amt): 
                    return False
            except Exception:
                pass
        return True

    results = [t for t in txns if in_range(t)]
    if not results:
        print("No matching results.\n")
        return
    print(f"\nFound {len(results)} result(s):")
    print(f"{'ID':<4} {'Date':<10} {'Type':<8} {'Amount':>10}  {'Category':<12}  Note")
    print("-"*70)
    for t in results:
        print(f"{t.id:<4} {t.date:<10} {t.kind:<8} {t.amount:>10}  {t.category:<12}  {t.note}")
    print()

def export_csv(current: User) -> None:
    """Export current user's transactions to CSV in ./data/USERNAME_transactions.csv"""
    txns = [t for t in load_txns() if t.username == current.username]
    if not txns:
        print("No transactions to export.\n")
        return
    out_path = os.path.join(DATA_DIR, f"{current.username}_transactions.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id","username","kind","amount","category","date","note"])
        for t in txns:
            writer.writerow([t.id, t.username, t.kind, t.amount, t.category, t.date, t.note])
    print(f"Exported to {out_path}\n")

# -------------------- Menus --------------------

def user_menu(current: User) -> None:
    """Menu shown after login."""
    while True:
        print("==== Finance Menu ====")
        print("1) Add transaction")
        print("2) List transactions")
        print("3) Edit transaction")
        print("4) Delete transaction")
        print("5) Dashboard")
        print("6) Monthly report")
        print("7) Category report")
        print("8) Search / filter")
        print("9) Export CSV")
        print("0) Logout")
        choice = input("Choose: ").strip()
        if choice == "1": add_transaction(current)
        elif choice == "2": list_transactions(current)
        elif choice == "3": edit_transaction(current)
        elif choice == "4": delete_transaction(current)
        elif choice == "5": dashboard(current)
        elif choice == "6": monthly_report(current)
        elif choice == "7": category_report(current)
        elif choice == "8": search_filter(current)
        elif choice == "9": export_csv(current)
        elif choice == "0":
            print("Logging out...\n")
            return
        else:
            print("Invalid choice.\n")

def main() -> None:
    ensure_data_files()
    while True:
        print("==== Personal Finance Manager ====")
        print("1) Login")
        print("2) Register")
        print("0) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            user = login()
            if user:
                user_menu(user)
        elif choice == "2":
            user = register()
            if user:
                user_menu(user)
        elif choice == "0":
            print("Bye!")
            break
        else:
            print("Invalid choice.\n")

if __name__ == "__main__":
    main()
