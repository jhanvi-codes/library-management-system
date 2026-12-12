# Library Management System

A command-line library system in Python with a SQLite database. It covers the
classic DBMS lab topics: schema design, foreign keys, joins and transactions.

## Features
- Add books (with number of copies) and members (by registration number)
- Search books by title or author
- Issue and return books, with availability tracking
- 14-day loan period, Rs 2/day late fine
- List overdue loans
- No third-party packages: uses Python's built-in `sqlite3`

## Requirements
Python 3.9 or newer.

## Usage
```bash
python library.py add-book "Introduction to Algorithms" "CLRS" --copies 3
python library.py add-member "Asha" 23BCE1001
python library.py search algo
python library.py issue 1 1
python library.py return 1
python library.py overdue
```
Data is stored in `library.db` (use `--db other.db` for a different file).

## Database schema
See [docs/SCHEMA.md](docs/SCHEMA.md) for the ER diagram and table details.

## Running tests
```bash
python -m unittest -v
```
Tests use an in-memory database, so they never touch `library.db`.

## Concepts practised
Relational schema design, SQL joins and aggregates, parameterised queries
(SQL-injection safe), OOP, exceptions, `argparse`.

## License
MIT
