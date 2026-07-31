# Library Management System

A simple command-line Library Management System built with Python and SQLite.

## Features

- Add and list books (tracks total vs. available copies)
- Register customers
- Issue books to customers (checks availability automatically)
- Return books with automatic late-fee calculation
- View a customer's summary: fees owed and currently issued books

## Tech Stack

- **Python 3** (standard library only — no external packages required)
- **SQLite** via the built-in `sqlite3` module

## Files

| File | Description |
|---|---|
| `library_management.py` | Main application: schema creation, all logic, and the CLI menu |
| `library_schema.sql` | Standalone SQL schema (for reference or use with another DB tool) |
| `library.db` | Created automatically on first run - the actual database file |

## Database Design

**Books**
| Column | Type | Description |
|---|---|---|
| book_id | INTEGER, PK | Unique book identifier |
| book_name | TEXT | Title of the book |
| author | TEXT | Author name |
| tot_copies | INTEGER | Total copies owned by the library |
| remaining_copies | INTEGER | Copies currently available to issue |

**Customer**
| Column | Type | Description |
|---|---|---|
| cust_id | INTEGER, PK | Unique customer identifier |
| cust_name | TEXT | Customer name |
| fees_paid | REAL | Accumulated late fees owed |

**IssuedBooks** (junction table)
| Column | Type | Description |
|---|---|---|
| issue_id | INTEGER, PK | Unique record id |
| cust_id | INTEGER, FK → Customer | Who issued the book |
| book_id | INTEGER, FK → Books | Which book was issued |
| issue_date | TEXT | Date the book was issued (YYYY-MM-DD) |
| return_date | TEXT, nullable | Date the book was returned (NULL while still out) |

> **Note:** `issued_books` is implemented as this separate table rather than a
> single column on `Customer`, since a customer can borrow multiple books over
> time and late-fee calculation needs an issue date per loan. The function
> `get_issued_books(cust_id)` returns the same information a text column would.

## Setup

1. Make sure Python 3 is installed:
   ```bash
   python3 --version
   ```
   No extra packages are needed — `sqlite3` ships with Python.

2. Place `library_management.py` (and optionally `library_schema.sql`) in a folder.

## Running the App

From a terminal in that folder:

```bash
python3 library_management.py
```

(Windows: `python library_management.py`)

You'll see a menu:

```
========== Library Management System ==========
1. Add Book
2. List Books
3. Add Customer
4. Issue Book
5. Return Book
6. Customer Summary
0. Exit
=================================================
```

Enter the number of the action you want and follow the prompts.

The first run creates `library.db` in the same folder — this file stores all
your data and persists between runs. Delete it to reset the library to empty.

## Configuration

Two constants at the top of `library_management.py` control loan behavior:

```python
LOAN_PERIOD_DAYS = 14     # days a book can be kept before it's overdue
FEE_PER_DAY_LATE = 5.0    # fee charged per day overdue
```

Adjust these to match your library's actual policy.

## Using the Functions Directly

You can also import the module and call functions programmatically, e.g. in a
Python shell or another script:

```python
import library_management as lm

lm.create_tables()
lm.add_book("Clean Code", "Robert Martin", 2)
lm.add_customer("Alice")
lm.issue_book(cust_id=1, book_id=1)
lm.return_book(cust_id=1, book_id=1)
lm.customer_summary(cust_id=1)
```

## Possible Extensions

- Book search by title/author
- Reservations/waitlists for fully-checked-out books
- Multiple copies of the same ISBN tracked individually
- Switch storage from SQLite to MySQL/PostgreSQL (swap `sqlite3` calls for
  `mysql.connector` or `psycopg2`)
