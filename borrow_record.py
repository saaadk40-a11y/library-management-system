"""
borrow_record.py
Defines the BorrowRecord class responsible for storing information
about a single borrow/return transaction.
"""


class BorrowRecord:
    """Represents a single borrowing transaction."""

    def __init__(self, borrow_id, book_id, book_title, borrower_name,
                 borrow_date, return_date=None, status="Borrowed"):
        self.borrow_id = borrow_id
        self.book_id = book_id
        self.book_title = book_title
        self.borrower_name = borrower_name
        self.borrow_date = borrow_date
        self.return_date = return_date
        self.status = status  # "Borrowed" or "Returned"

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def to_dict(self):
        """Convert the BorrowRecord object into a dictionary."""
        return {
            "borrow_id": self.borrow_id,
            "book_id": self.book_id,
            "book_title": self.book_title,
            "borrower_name": self.borrower_name,
            "borrow_date": self.borrow_date,
            "return_date": self.return_date,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a BorrowRecord object from a dictionary."""
        return cls(
            borrow_id=data["borrow_id"],
            book_id=data["book_id"],
            book_title=data["book_title"],
            borrower_name=data["borrower_name"],
            borrow_date=data["borrow_date"],
            return_date=data.get("return_date"),
            status=data.get("status", "Borrowed"),
        )

    def __str__(self):
        return (
            f"[{self.borrow_id}] {self.book_title} (BookID: {self.book_id}) "
            f"-> {self.borrower_name} | Borrowed: {self.borrow_date} | "
            f"Returned: {self.return_date or '---'} | Status: {self.status}"
        )
