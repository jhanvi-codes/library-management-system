"""Library Management System backed by SQLite.

Manage books and members, issue and return books, and compute late fines.
"""

from __future__ import annotations

import argparse
import sqlite3
from datetime import date, timedelta

LOAN_DAYS = 14
FINE_PER_DAY = 2  # rupees

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    copies INTEGER NOT NULL CHECK (copies >= 0)
);
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    reg_no TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL REFERENCES books(id),
    member_id INTEGER NOT NULL REFERENCES members(id),
    issued_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    returned_on TEXT
);
"""


class LibraryError(Exception):
    pass


class Library:
    def __init__(self, path: str = "library.db") -> None:
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # ---- books -------------------------------------------------------
    def add_book(self, title: str, author: str, copies: int = 1) -> int:
        cur = self.db.execute(
            "INSERT INTO books (title, author, copies) VALUES (?, ?, ?)", (title, author, copies)
        )
        self.db.commit()
        return cur.lastrowid

    def available(self, book_id: int) -> int:
        row = self.db.execute("SELECT copies FROM books WHERE id = ?", (book_id,)).fetchone()
        if row is None:
            raise LibraryError(f"No book with id {book_id}")
        out = self.db.execute(
            "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_on IS NULL", (book_id,)
        ).fetchone()[0]
        return row["copies"] - out

    def search(self, text: str) -> list[sqlite3.Row]:
        like = f"%{text}%"
        return self.db.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title", (like, like)
        ).fetchall()

    # ---- members -----------------------------------------------------
    def add_member(self, name: str, reg_no: str) -> int:
        try:
            cur = self.db.execute("INSERT INTO members (name, reg_no) VALUES (?, ?)", (name, reg_no))
        except sqlite3.IntegrityError as e:
            raise LibraryError(f"Member {reg_no} already exists") from e
        self.db.commit()
        return cur.lastrowid

    # ---- loans -------------------------------------------------------
    def issue(self, book_id: int, member_id: int, today: date | None = None) -> int:
        today = today or date.today()
        if self.available(book_id) <= 0:
            raise LibraryError("No copies available")
        if not self.db.execute("SELECT 1 FROM members WHERE id = ?", (member_id,)).fetchone():
            raise LibraryError(f"No member with id {member_id}")
        cur = self.db.execute(
            "INSERT INTO loans (book_id, member_id, issued_on, due_on) VALUES (?, ?, ?, ?)",
            (book_id, member_id, today.isoformat(), (today + timedelta(days=LOAN_DAYS)).isoformat()),
        )
        self.db.commit()
        return cur.lastrowid

    def return_book(self, loan_id: int, today: date | None = None) -> int:
        """Mark a loan returned; returns the fine in rupees."""
        today = today or date.today()
        row = self.db.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
        if row is None or row["returned_on"] is not None:
            raise LibraryError("No open loan with that id")
        self.db.execute("UPDATE loans SET returned_on = ? WHERE id = ?", (today.isoformat(), loan_id))
        self.db.commit()
        return fine(date.fromisoformat(row["due_on"]), today)

    def overdue(self, today: date | None = None) -> list[sqlite3.Row]:
        today = today or date.today()
        return self.db.execute(
            """SELECT loans.id, books.title, members.name, members.reg_no, loans.due_on
               FROM loans JOIN books ON books.id = loans.book_id
               JOIN members ON members.id = loans.member_id
               WHERE returned_on IS NULL AND due_on < ? ORDER BY due_on""",
            (today.isoformat(),),
        ).fetchall()


def fine(due: date, returned: date) -> int:
    return max(0, (returned - due).days) * FINE_PER_DAY


def main() -> None:
    p = argparse.ArgumentParser(description="Library Management System")
    p.add_argument("--db", default="library.db")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("add-book"); b.add_argument("title"); b.add_argument("author"); b.add_argument("--copies", type=int, default=1)
    m = sub.add_parser("add-member"); m.add_argument("name"); m.add_argument("reg_no")
    s = sub.add_parser("search"); s.add_argument("text")
    i = sub.add_parser("issue"); i.add_argument("book_id", type=int); i.add_argument("member_id", type=int)
    r = sub.add_parser("return"); r.add_argument("loan_id", type=int)
    sub.add_parser("overdue")
    a = p.parse_args()

    lib = Library(a.db)
    try:
        if a.cmd == "add-book":
            print(f"Added book #{lib.add_book(a.title, a.author, a.copies)}")
        elif a.cmd == "add-member":
            print(f"Added member #{lib.add_member(a.name, a.reg_no)}")
        elif a.cmd == "search":
            for row in lib.search(a.text):
                print(f"#{row['id']:<4} {row['title']} — {row['author']}  ({lib.available(row['id'])}/{row['copies']} available)")
        elif a.cmd == "issue":
            print(f"Issued. Loan #{lib.issue(a.book_id, a.member_id)}, due in {LOAN_DAYS} days.")
        elif a.cmd == "return":
            f = lib.return_book(a.loan_id)
            print(f"Returned. Fine: Rs {f}" if f else "Returned on time.")
        elif a.cmd == "overdue":
            for row in lib.overdue():
                print(f"Loan #{row['id']}: '{row['title']}' — {row['name']} ({row['reg_no']}), due {row['due_on']}")
    except LibraryError as e:
        raise SystemExit(f"Error: {e}")
    finally:
        lib.close()


if __name__ == "__main__":
    main()
