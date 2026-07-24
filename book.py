"""
book.py
Defines the Book class responsible for storing and validating
information about a single book in the library.
"""

from datetime import datetime


class Book:
    """Represents a single book record in the library."""

    def __init__(self, book_id, title, author, category,
                 publication_year, total_copies, available_copies=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.publication_year = publication_year
        self.total_copies = total_copies
        # If available_copies isn't given (new book), it equals total_copies
        self.available_copies = (
            total_copies if available_copies is None else available_copies
        )

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    @staticmethod
    def validate(title, author, publication_year, total_copies):
        """Raises ValueError if any field is invalid."""
        if not title or not str(title).strip():
            raise ValueError("Title cannot be empty.")
        if not author or not str(author).strip():
            raise ValueError("Author cannot be empty.")

        current_year = datetime.now().year
        try:
            publication_year = int(publication_year)
        except (ValueError, TypeError):
            raise ValueError("Publication year must be a number.")
        if publication_year < 1450 or publication_year > current_year:
            raise ValueError(
                f"Publication year must be between 1450 and {current_year}."
            )

        try:
            total_copies = int(total_copies)
        except (ValueError, TypeError):
            raise ValueError("Total copies must be a number.")
        if total_copies < 0:
            raise ValueError("Total copies cannot be negative.")

        return True

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def to_dict(self):
        """Convert the Book object into a dictionary (for JSON storage)."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "publication_year": self.publication_year,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Book object from a dictionary (loaded from JSON)."""
        return cls(
            book_id=data["book_id"],
            title=data["title"],
            author=data["author"],
            category=data["category"],
            publication_year=data["publication_year"],
            total_copies=data["total_copies"],
            available_copies=data.get("available_copies", data["total_copies"]),
        )

    def __str__(self):
        return (
            f"[{self.book_id}] {self.title} by {self.author} "
            f"({self.category}, {self.publication_year}) - "
            f"Available: {self.available_copies}/{self.total_copies}"
        )
