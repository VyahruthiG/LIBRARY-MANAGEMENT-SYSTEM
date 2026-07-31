-- =========================================================
-- Library Management System - Schema
-- =========================================================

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

-- issued_books can't cleanly be a single column in a relational table
-- (a customer can issue several books, and we need issue dates to
-- calculate late fees), so it's implemented as a junction table below.
-- The Python code exposes a get_issued_books(cust_id) helper so it
-- behaves exactly like the "issued_books" field you asked for.

CREATE TABLE IF NOT EXISTS IssuedBooks (
    issue_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    cust_id      INTEGER NOT NULL,
    book_id      INTEGER NOT NULL,
    issue_date   TEXT NOT NULL,
    return_date  TEXT,
    FOREIGN KEY (cust_id) REFERENCES Customer(cust_id),
    FOREIGN KEY (book_id) REFERENCES Books(book_id)
);
