# Library Management System (Advanced)

A command-line **Library Management System** built with Python, using
Object-Oriented Programming, JSON file storage, and exception handling.
Librarians can add, search, update, and delete books, manage borrowing
and returning, and generate library-wide reports.

## Features

- **Add Book** — add a new book with ID, title, author, category, year, and copies.
- **View Books** — list every book currently in the library.
- **Search Book** — search by exact Book ID or partial (case-insensitive) title.
- **Update Book** — edit any field of an existing book.
- **Delete Book** — remove a book (blocked while any copy is currently borrowed).
- **Borrow Book** — borrow a book if a copy is available; auto-generates a Borrow ID.
- **Return Book** — return a borrowed book (blocked if already returned).
- **View Borrowed Books** — list all currently active borrow records.
- **Generate Report** — writes `library_report.txt` with library-wide statistics.
- **Bonus features implemented:**
  1. Sort books by title, author, or publication year.
  2. Show the top 5 most borrowed books.
  3. Partial, case-insensitive title search.
  4. Display overdue books (borrowed for more than 30 days).
  5. Export all books to a CSV file.
  6. Auto-generated, sequential Borrow IDs (e.g. `B0001`, `B0002`, ...).

## Technologies Used

- Python 3
- Standard library only: `json`, `os`, `csv`, `datetime`
- Object-Oriented Programming (classes, encapsulation)
- Custom exception hierarchy for domain-specific errors
- JSON file persistence (`books.json`, `borrow_records.json`)

## How to Run

1. Make sure Python 3.8+ is installed.
2. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd LibraryManagementSystem
   ```
3. Run the application:
   ```bash
   python3 main.py
   ```
4. Use the on-screen menu to manage books and borrow records. All data is
   automatically saved to `books.json` and `borrow_records.json` after
   every change.

## Folder Structure

```
LibraryManagementSystem/
│── main.py                 # CLI entry point / menu
│── book.py                 # Book class (data + validation)
│── borrow_record.py         # BorrowRecord class
│── library_manager.py       # Core logic: CRUD, borrow/return, reports
│── books.json                # Persisted book data (sample data included)
│── borrow_records.json       # Persisted borrow record data (sample data included)
│── library_report.txt        # Most recently generated report
│── books_export.csv          # Sample CSV export (bonus feature)
│── README.md
```

## Design Notes

- **`Book`** and **`BorrowRecord`** are plain data classes with `to_dict()` /
  `from_dict()` methods used for JSON serialization.
- **`LibraryManager`** owns all business logic: loading/saving JSON,
  validating input, and enforcing rules such as:
  - Duplicate Book IDs are rejected.
  - Title/author cannot be empty.
  - Publication year must be realistic (1450–current year).
  - Copies cannot be negative.
  - A book cannot be borrowed if no copies remain.
  - A borrow record cannot be returned twice.
  - A book cannot be deleted while any copy is out on loan.
- Domain errors are raised as specific exception types
  (`DuplicateBookError`, `NoAvailableCopyError`, `BookNotFoundError`,
  `BorrowRecordNotFoundError`, `BookCurrentlyBorrowedError`), all inheriting
  from a common `LibraryError`, and are caught and displayed cleanly by
  `main.py`.

## Sample Data

`books.json` and `borrow_records.json` ship with sample entries (7 books
across 5 categories, and a handful of borrow/return transactions) so you
can explore every menu option immediately after cloning.
