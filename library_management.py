"""
Library Management System
--------------------------
Tables: Books, Customer, IssuedBooks (junction table linking Customer <-> Books)

Run this file directly for an interactive command-line menu.
"""

import sqlite3
from datetime import datetime, timedelta

DB_NAME = "library.db"
LOAN_PERIOD_DAYS = 14
FEE_PER_DAY_LATE = 5.0  # currency units per day overdue


# ---------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS Books (
        book_id           INTEGER PRIMARY KEY AUTOINCREMENT,
        book_name         TEXT NOT NULL,
        author            TEXT NOT NULL,
        tot_copies        INTEGER NOT NULL CHECK (tot_copies >= 0),
        remaining_copies  INTEGER NOT NULL CHECK (remaining_copies >= 0)
    );

    CREATE TABLE IF NOT EXISTS Customer (
        cust_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        cust_name   TEXT NOT NULL,
        fees_paid   REAL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS IssuedBooks (
        issue_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        cust_id      INTEGER NOT NULL,
        book_id      INTEGER NOT NULL,
        issue_date   TEXT NOT NULL,
        return_date  TEXT,
        FOREIGN KEY (cust_id) REFERENCES Customer(cust_id),
        FOREIGN KEY (book_id) REFERENCES Books(book_id)
    );
    """)
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# Book operations
# ---------------------------------------------------------------------
def add_book(book_name, author, tot_copies):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Books (book_name, author, tot_copies, remaining_copies) "
        "VALUES (?, ?, ?, ?)",
        (book_name, author, tot_copies, tot_copies),
    )
    conn.commit()
    print(f"Added book '{book_name}' (id={cur.lastrowid}) with {tot_copies} copies.")
    conn.close()


def list_books():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT book_id, book_name, author, tot_copies, remaining_copies FROM Books")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No books in the catalog.")
        return
    print(f"{'ID':<4}{'Title':<25}{'Author':<20}{'Total':<8}{'Available':<10}")
    for r in rows:
        print(f"{r[0]:<4}{r[1]:<25}{r[2]:<20}{r[3]:<8}{r[4]:<10}")


# ---------------------------------------------------------------------
# Customer operations
# ---------------------------------------------------------------------
def add_customer(cust_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Customer (cust_name, fees_paid) VALUES (?, 0)", (cust_name,)
    )
    conn.commit()
    print(f"Added customer '{cust_name}' (id={cur.lastrowid}).")
    conn.close()


def get_issued_books(cust_id):
    """Returns list of currently-issued (book_id, book_name, issue_date) for a customer."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT b.book_id, b.book_name, ib.issue_date
           FROM IssuedBooks ib
           JOIN Books b ON b.book_id = ib.book_id
           WHERE ib.cust_id = ? AND ib.return_date IS NULL""",
        (cust_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


# ---------------------------------------------------------------------
# Core library actions
# ---------------------------------------------------------------------
def issue_book(cust_id, book_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT remaining_copies FROM Books WHERE book_id = ?", (book_id,))
    row = cur.fetchone()
    if row is None:
        print("Book not found.")
        conn.close()
        return
    if row[0] <= 0:
        print("No copies currently available for this book.")
        conn.close()
        return

    cur.execute("SELECT cust_id FROM Customer WHERE cust_id = ?", (cust_id,))
    if cur.fetchone() is None:
        print("Customer not found.")
        conn.close()
        return

    issue_date = datetime.now().strftime("%Y-%m-%d")
    cur.execute(
        "INSERT INTO IssuedBooks (cust_id, book_id, issue_date, return_date) "
        "VALUES (?, ?, ?, NULL)",
        (cust_id, book_id, issue_date),
    )
    cur.execute(
        "UPDATE Books SET remaining_copies = remaining_copies - 1 WHERE book_id = ?",
        (book_id,),
    )
    conn.commit()
    print(f"Book {book_id} issued to customer {cust_id} on {issue_date}.")
    conn.close()


def return_book(cust_id, book_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """SELECT issue_id, issue_date FROM IssuedBooks
           WHERE cust_id = ? AND book_id = ? AND return_date IS NULL
           ORDER BY issue_date LIMIT 1""",
        (cust_id, book_id),
    )
    row = cur.fetchone()
    if row is None:
        print("No active issue record found for this customer/book.")
        conn.close()
        return

    issue_id, issue_date_str = row
    issue_date = datetime.strptime(issue_date_str, "%Y-%m-%d")
    return_date = datetime.now()
    due_date = issue_date + timedelta(days=LOAN_PERIOD_DAYS)

    late_days = max((return_date - due_date).days, 0)
    fee = late_days * FEE_PER_DAY_LATE

    cur.execute(
        "UPDATE IssuedBooks SET return_date = ? WHERE issue_id = ?",
        (return_date.strftime("%Y-%m-%d"), issue_id),
    )
    cur.execute(
        "UPDATE Books SET remaining_copies = remaining_copies + 1 WHERE book_id = ?",
        (book_id,),
    )
    if fee > 0:
        cur.execute(
            "UPDATE Customer SET fees_paid = fees_paid + ? WHERE cust_id = ?",
            (fee, cust_id),
        )

    conn.commit()
    if fee > 0:
        print(f"Book returned. {late_days} day(s) late -> late fee of {fee:.2f} added.")
    else:
        print("Book returned on time. No late fee.")
    conn.close()


def customer_summary(cust_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT cust_name, fees_paid FROM Customer WHERE cust_id = ?", (cust_id,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        print("Customer not found.")
        return
    name, fees_paid = row
    issued = get_issued_books(cust_id)
    print(f"\nCustomer: {name} (id={cust_id})")
    print(f"Total late fees owed: {fees_paid:.2f}")
    if issued:
        print("Currently issued books:")
        for book_id, book_name, issue_date in issued:
            print(f"  - [{book_id}] {book_name} (issued {issue_date})")
    else:
        print("No books currently issued.")


# ---------------------------------------------------------------------
# CLI menu
# ---------------------------------------------------------------------
def main():
    create_tables()
    menu = """
========== Library Management System ==========
1. Add Book
2. List Books
3. Add Customer
4. Issue Book
5. Return Book
6. Customer Summary
0. Exit
=================================================
"""
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()

        if choice == "1":
            name = input("Book name: ").strip()
            author = input("Author: ").strip()
            copies = int(input("Total copies: ").strip())
            add_book(name, author, copies)

        elif choice == "2":
            list_books()

        elif choice == "3":
            name = input("Customer name: ").strip()
            add_customer(name)

        elif choice == "4":
            cust_id = int(input("Customer id: ").strip())
            book_id = int(input("Book id: ").strip())
            issue_book(cust_id, book_id)

        elif choice == "5":
            cust_id = int(input("Customer id: ").strip())
            book_id = int(input("Book id: ").strip())
            return_book(cust_id, book_id)

        elif choice == "6":
            cust_id = int(input("Customer id: ").strip())
            customer_summary(cust_id)

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
