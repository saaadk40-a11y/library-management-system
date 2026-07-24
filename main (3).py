"""
main.py
Entry point for the Library Management System.
Displays a menu and dispatches user choices to the LibraryManager.
"""

from library_manager import (
    LibraryManager,
    LibraryError,
    BookNotFoundError,
    DuplicateBookError,
    NoAvailableCopyError,
    BorrowRecordNotFoundError,
    BookCurrentlyBorrowedError,
)


MENU = """
========== Library Management ==========
1. Add Book
2. View Books
3. Search Book
4. Update Book
5. Delete Book
6. Borrow Book
7. Return Book
8. View Borrowed Books
9. Generate Report
10. Sort Books (bonus)
11. Top 5 Most Borrowed Books (bonus)
12. Show Overdue Books (bonus)
13. Export Books to CSV (bonus)
14. Exit
==========================================
"""


def print_book(book):
    print(book)


def print_record(record):
    print(record)


def add_book_flow(manager):
    print("\n-- Add New Book --")
    book_id = input("Book ID: ").strip()
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    category = input("Category: ").strip()
    year = input("Publication Year: ").strip()
    copies = input("Total Copies: ").strip()
    try:
        book = manager.add_book(book_id, title, author, category, year, copies)
        print(f"Book added successfully: {book}")
    except (ValueError, DuplicateBookError) as e:
        print(f"[Error] {e}")


def view_books_flow(manager):
    print("\n-- All Books --")
    books = manager.view_books()
    if not books:
        print("No books in the library yet.")
        return
    for b in books:
        print_book(b)


def search_book_flow(manager):
    print("\n-- Search Book (by Book ID or Title) --")
    keyword = input("Enter Book ID or Title: ").strip()
    results = manager.search_book(keyword)
    if not results:
        print("No matching books found.")
        return
    for b in results:
        print_book(b)


def update_book_flow(manager):
    print("\n-- Update Book --")
    book_id = input("Book ID to update: ").strip()
    print("Leave a field blank to keep its current value.")
    title = input("New Title: ").strip()
    author = input("New Author: ").strip()
    category = input("New Category: ").strip()
    year = input("New Publication Year: ").strip()
    copies = input("New Total Copies: ").strip()
    try:
        book = manager.update_book(
            book_id,
            title=title or None,
            author=author or None,
            category=category or None,
            publication_year=year or None,
            total_copies=copies or None,
        )
        print(f"Book updated successfully: {book}")
    except (ValueError, BookNotFoundError) as e:
        print(f"[Error] {e}")


def delete_book_flow(manager):
    print("\n-- Delete Book --")
    book_id = input("Book ID to delete: ").strip()
    try:
        manager.delete_book(book_id)
        print("Book deleted successfully.")
    except (BookNotFoundError, BookCurrentlyBorrowedError) as e:
        print(f"[Error] {e}")


def borrow_book_flow(manager):
    print("\n-- Borrow Book --")
    book_id = input("Book ID: ").strip()
    borrower = input("Borrower's Name: ").strip()
    try:
        record = manager.borrow_book(book_id, borrower)
        print(f"Book borrowed successfully: {record}")
    except (ValueError, BookNotFoundError, NoAvailableCopyError) as e:
        print(f"[Error] {e}")


def return_book_flow(manager):
    print("\n-- Return Book --")
    borrow_id = input("Borrow ID: ").strip()
    try:
        record = manager.return_book(borrow_id)
        print(f"Book returned successfully: {record}")
    except (ValueError, BorrowRecordNotFoundError) as e:
        print(f"[Error] {e}")


def view_borrowed_books_flow(manager):
    print("\n-- Currently Borrowed Books --")
    records = manager.view_borrowed_books()
    if not records:
        print("No books are currently borrowed.")
        return
    for r in records:
        print_record(r)


def generate_report_flow(manager):
    print("\n-- Generating Report --")
    report = manager.generate_report()
    print(report)
    print("\nReport saved to library_report.txt")


def sort_books_flow(manager):
    print("\n-- Sort Books --")
    print("Sort by: 1) Title  2) Author  3) Publication Year")
    choice = input("Choose an option: ").strip()
    key_map = {"1": "title", "2": "author", "3": "publication_year"}
    key = key_map.get(choice)
    if not key:
        print("Invalid choice.")
        return
    try:
        for b in manager.sort_books(key):
            print_book(b)
    except ValueError as e:
        print(f"[Error] {e}")


def top_borrowed_flow(manager):
    print("\n-- Top 5 Most Borrowed Books --")
    results = manager.top_borrowed_books(5)
    if not results:
        print("No borrow history yet.")
        return
    for i, (book, count) in enumerate(results, start=1):
        title = book.title if book else "Unknown (deleted book)"
        print(f"{i}. {title} - borrowed {count} time(s)")


def overdue_books_flow(manager):
    print("\n-- Overdue Books (borrowed more than 30 days) --")
    records = manager.overdue_books(30)
    if not records:
        print("No overdue books.")
        return
    for r in records:
        print_record(r)


def export_csv_flow(manager):
    print("\n-- Export Books to CSV --")
    try:
        filename = manager.export_books_to_csv()
        print(f"Books exported successfully to {filename}")
    except LibraryError as e:
        print(f"[Error] {e}")


def main():
    manager = LibraryManager()

    actions = {
        "1": lambda: add_book_flow(manager),
        "2": lambda: view_books_flow(manager),
        "3": lambda: search_book_flow(manager),
        "4": lambda: update_book_flow(manager),
        "5": lambda: delete_book_flow(manager),
        "6": lambda: borrow_book_flow(manager),
        "7": lambda: return_book_flow(manager),
        "8": lambda: view_borrowed_books_flow(manager),
        "9": lambda: generate_report_flow(manager),
        "10": lambda: sort_books_flow(manager),
        "11": lambda: top_borrowed_flow(manager),
        "12": lambda: overdue_books_flow(manager),
        "13": lambda: export_csv_flow(manager),
    }

    while True:
        print(MENU)
        choice = input("Enter your choice: ").strip()

        if choice == "14":
            print("Thank you for using the Library Management System. Goodbye!")
            break

        action = actions.get(choice)
        if not action:
            print("Invalid choice. Please select a valid menu option.")
            continue

        try:
            action()
        except LibraryError as e:
            print(f"[Library Error] {e}")
        except Exception as e:
            print(f"[Unexpected Error] {e}")


if __name__ == "__main__":
    main()
