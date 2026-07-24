"""
library_manager.py
Defines the LibraryManager class, which is the core engine of the
Library Management System. It handles:
    - Loading/saving JSON data
    - Book CRUD operations
    - Borrow / Return operations
    - Report generation
    - Bonus features (sorting, top borrowed, partial search, overdue, CSV export)
"""

import json
import os
import csv
from datetime import datetime

from book import Book
from borrow_record import BorrowRecord


# ----------------------------------------------------------------------
# Custom Exceptions
# ----------------------------------------------------------------------
class LibraryError(Exception):
    """Base exception for all library-related errors."""
    pass


class BookNotFoundError(LibraryError):
    pass


class DuplicateBookError(LibraryError):
    pass


class NoAvailableCopyError(LibraryError):
    pass


class BorrowRecordNotFoundError(LibraryError):
    pass


class BookCurrentlyBorrowedError(LibraryError):
    pass


class LibraryManager:
    """Central manager for books and borrow records."""

    def __init__(self, books_file="books.json", borrow_file="borrow_records.json"):
        self.books_file = books_file
        self.borrow_file = borrow_file
        self.books = {}            # book_id -> Book
        self.borrow_records = []   # list of BorrowRecord
        self.load_books()
        self.load_borrow_records()

    # ------------------------------------------------------------------
    # File Handling / JSON
    # ------------------------------------------------------------------
    def load_books(self):
        """Load books from the JSON file into memory."""
        if not os.path.exists(self.books_file):
            self.books = {}
            return
        try:
            with open(self.books_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    self.books = {}
                    return
                data = json.loads(content)
                self.books = {
                    item["book_id"]: Book.from_dict(item) for item in data
                }
        except (json.JSONDecodeError, OSError) as e:
            print(f"[Warning] Could not load books.json ({e}). Starting fresh.")
            self.books = {}

    def save_books(self):
        """Persist all books to the JSON file."""
        try:
            with open(self.books_file, "w", encoding="utf-8") as f:
                json.dump(
                    [book.to_dict() for book in self.books.values()],
                    f, indent=4
                )
        except OSError as e:
            print(f"[Error] Could not save books.json: {e}")

    def load_borrow_records(self):
        """Load borrow records from the JSON file into memory."""
        if not os.path.exists(self.borrow_file):
            self.borrow_records = []
            return
        try:
            with open(self.borrow_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    self.borrow_records = []
                    return
                data = json.loads(content)
                self.borrow_records = [BorrowRecord.from_dict(r) for r in data]
        except (json.JSONDecodeError, OSError) as e:
            print(f"[Warning] Could not load borrow_records.json ({e}). Starting fresh.")
            self.borrow_records = []

    def save_borrow_records(self):
        """Persist all borrow records to the JSON file."""
        try:
            with open(self.borrow_file, "w", encoding="utf-8") as f:
                json.dump(
                    [r.to_dict() for r in self.borrow_records],
                    f, indent=4
                )
        except OSError as e:
            print(f"[Error] Could not save borrow_records.json: {e}")

    # ------------------------------------------------------------------
    # Book CRUD
    # ------------------------------------------------------------------
    def add_book(self, book_id, title, author, category,
                 publication_year, total_copies):
        book_id = str(book_id).strip()
        if not book_id:
            raise ValueError("Book ID cannot be empty.")
        if book_id in self.books:
            raise DuplicateBookError(f"Book ID '{book_id}' already exists.")

        Book.validate(title, author, publication_year, total_copies)

        book = Book(
            book_id=book_id,
            title=title.strip(),
            author=author.strip(),
            category=category.strip() if category else "Uncategorized",
            publication_year=int(publication_year),
            total_copies=int(total_copies),
            available_copies=int(total_copies),
        )
        self.books[book_id] = book
        self.save_books()
        return book

    def view_books(self):
        """Return a list of all books."""
        return list(self.books.values())

    def search_book(self, keyword):
        """
        Search by exact Book ID or by title (partial, case-insensitive).
        Returns a list of matching Book objects.
        """
        keyword = str(keyword).strip()
        if keyword in self.books:
            return [self.books[keyword]]

        keyword_lower = keyword.lower()
        return [
            b for b in self.books.values()
            if keyword_lower in b.title.lower()
        ]

    def update_book(self, book_id, title=None, author=None, category=None,
                     publication_year=None, total_copies=None):
        book = self.books.get(str(book_id))
        if not book:
            raise BookNotFoundError(f"Book ID '{book_id}' not found.")

        new_title = title if title not in (None, "") else book.title
        new_author = author if author not in (None, "") else book.author
        new_year = publication_year if publication_year not in (None, "") else book.publication_year
        new_total = total_copies if total_copies not in (None, "") else book.total_copies

        Book.validate(new_title, new_author, new_year, new_total)
        new_total = int(new_total)

        borrowed_count = book.total_copies - book.available_copies
        if new_total < borrowed_count:
            raise ValueError(
                f"Cannot set total copies below number currently borrowed "
                f"({borrowed_count})."
            )

        book.title = new_title.strip()
        book.author = new_author.strip()
        book.category = category.strip() if category else book.category
        book.publication_year = int(new_year)
        book.available_copies = new_total - borrowed_count
        book.total_copies = new_total

        self.save_books()
        return book

    def delete_book(self, book_id):
        book = self.books.get(str(book_id))
        if not book:
            raise BookNotFoundError(f"Book ID '{book_id}' not found.")

        if book.available_copies < book.total_copies:
            raise BookCurrentlyBorrowedError(
                f"Cannot delete '{book.title}' — it is currently borrowed."
            )

        del self.books[str(book_id)]
        self.save_books()
        return True

    # ------------------------------------------------------------------
    # Borrow / Return
    # ------------------------------------------------------------------
    def _generate_borrow_id(self):
        """Auto-generate the next Borrow ID (e.g. B0001, B0002, ...)."""
        if not self.borrow_records:
            return "B0001"
        max_num = 0
        for r in self.borrow_records:
            try:
                num = int(str(r.borrow_id).lstrip("B"))
                max_num = max(max_num, num)
            except ValueError:
                continue
        return f"B{max_num + 1:04d}"

    def borrow_book(self, book_id, borrower_name):
        book = self.books.get(str(book_id))
        if not book:
            raise BookNotFoundError(f"Book ID '{book_id}' not found.")
        if not borrower_name or not borrower_name.strip():
            raise ValueError("Borrower name cannot be empty.")
        if book.available_copies <= 0:
            raise NoAvailableCopyError(
                f"No available copies of '{book.title}' to borrow."
            )

        borrow_id = self._generate_borrow_id()
        record = BorrowRecord(
            borrow_id=borrow_id,
            book_id=book.book_id,
            book_title=book.title,
            borrower_name=borrower_name.strip(),
            borrow_date=datetime.now().strftime("%Y-%m-%d"),
            return_date=None,
            status="Borrowed",
        )
        book.available_copies -= 1
        self.borrow_records.append(record)
        self.save_books()
        self.save_borrow_records()
        return record

    def return_book(self, borrow_id):
        record = next(
            (r for r in self.borrow_records if r.borrow_id == str(borrow_id)),
            None
        )
        if not record:
            raise BorrowRecordNotFoundError(f"Borrow ID '{borrow_id}' not found.")
        if record.status == "Returned":
            raise ValueError(f"Borrow ID '{borrow_id}' has already been returned.")

        record.status = "Returned"
        record.return_date = datetime.now().strftime("%Y-%m-%d")

        book = self.books.get(record.book_id)
        if book:
            book.available_copies = min(book.available_copies + 1, book.total_copies)

        self.save_books()
        self.save_borrow_records()
        return record

    def view_borrowed_books(self):
        """Return all records currently in 'Borrowed' status."""
        return [r for r in self.borrow_records if r.status == "Borrowed"]

    # ------------------------------------------------------------------
    # Report Generation
    # ------------------------------------------------------------------
    def generate_report(self, filename="library_report.txt"):
        total_books = sum(b.total_copies for b in self.books.values())
        total_available = sum(b.available_copies for b in self.books.values())
        total_borrowed = total_books - total_available

        categories = {}
        for b in self.books.values():
            categories[b.category] = categories.get(b.category, 0) + 1

        borrow_counts = {}
        for r in self.borrow_records:
            borrow_counts[r.book_id] = borrow_counts.get(r.book_id, 0) + 1

        most_borrowed_line = "No borrow history yet."
        if borrow_counts:
            top_book_id = max(borrow_counts, key=borrow_counts.get)
            top_title = (
                self.books[top_book_id].title
                if top_book_id in self.books
                else "Unknown (deleted book)"
            )
            most_borrowed_line = f"{top_title} (Book ID: {top_book_id}) - {borrow_counts[top_book_id]} times"

        active_borrowers = len({
            r.borrower_name for r in self.borrow_records if r.status == "Borrowed"
        })

        lines = []
        lines.append("=" * 50)
        lines.append("            LIBRARY MANAGEMENT REPORT")
        lines.append("=" * 50)
        lines.append(f"Total Books (unique titles):      {len(self.books)}")
        lines.append(f"Total Copies (all books):         {total_books}")
        lines.append(f"Total Available Copies:           {total_available}")
        lines.append(f"Total Borrowed Copies:             {total_borrowed}")
        lines.append("")
        lines.append("Books per Category:")
        if categories:
            for cat, count in categories.items():
                lines.append(f"   - {cat}: {count}")
        else:
            lines.append("   (No books in library)")
        lines.append("")
        lines.append(f"Most Borrowed Book:               {most_borrowed_line}")
        lines.append(f"Number of Active Borrowers:        {active_borrowers}")
        lines.append("")
        lines.append(f"Report Generated On:              {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 50)

        report_text = "\n".join(lines)

        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report_text)
        except OSError as e:
            print(f"[Error] Could not write report: {e}")

        return report_text

    # ------------------------------------------------------------------
    # Bonus Features
    # ------------------------------------------------------------------
    def sort_books(self, key="title"):
        """Sort books by 'title', 'author', or 'publication_year'."""
        valid_keys = ("title", "author", "publication_year")
        if key not in valid_keys:
            raise ValueError(f"Sort key must be one of {valid_keys}.")
        return sorted(
            self.books.values(),
            key=lambda b: (str(getattr(b, key)).lower() if key != "publication_year" else getattr(b, key))
        )

    def top_borrowed_books(self, n=5):
        """Return the top-n most borrowed books as (Book, count) tuples."""
        borrow_counts = {}
        for r in self.borrow_records:
            borrow_counts[r.book_id] = borrow_counts.get(r.book_id, 0) + 1

        ranked = sorted(borrow_counts.items(), key=lambda x: x[1], reverse=True)
        results = []
        for book_id, count in ranked[:n]:
            book = self.books.get(book_id)
            results.append((book, count))
        return results

    def search_partial_title(self, text):
        """Case-insensitive partial title search."""
        text_lower = text.lower().strip()
        return [b for b in self.books.values() if text_lower in b.title.lower()]

    def overdue_books(self, days=30):
        """Return borrow records that are still 'Borrowed' and older than `days`."""
        overdue = []
        today = datetime.now()
        for r in self.borrow_records:
            if r.status != "Borrowed":
                continue
            try:
                borrowed_on = datetime.strptime(r.borrow_date, "%Y-%m-%d")
            except ValueError:
                continue
            if (today - borrowed_on).days > days:
                overdue.append(r)
        return overdue

    def export_books_to_csv(self, filename="books_export.csv"):
        """Export all books to a CSV file."""
        try:
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Book ID", "Title", "Author", "Category",
                    "Publication Year", "Total Copies", "Available Copies"
                ])
                for b in self.books.values():
                    writer.writerow([
                        b.book_id, b.title, b.author, b.category,
                        b.publication_year, b.total_copies, b.available_copies
                    ])
            return filename
        except OSError as e:
            raise LibraryError(f"Could not export CSV: {e}")
