from datetime import datetime, timezone

from app.models.book import Book
from app.models.user import User
from database.db import db


def required_id(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is mandatory.")
    return value.strip()


class LibraryService:
    @staticmethod
    def add_user(user_id, name, email, role="Student"):
        record = User(user_id, name, email, role).to_dict()
        with db.lock:
            user_id = record["user_id"]
            if user_id in db.users:
                raise ValueError(f"User with ID '{user_id}' already exists.")
            db.users[user_id] = record
            return record.copy()

    @staticmethod
    def get_user(user_id):
        user_id = required_id(user_id, "user_id")
        with db.lock:
            user = db.users.get(user_id)
            return user.copy() if user else None

    @staticmethod
    def delete_user(user_id):
        user_id = required_id(user_id, "user_id")
        with db.lock:
            user = db.users.get(user_id)
            if not user:
                raise ValueError(f"User '{user_id}' not found.")
            if user["active_loans"] > 0:
                raise ValueError(
                    f"Cannot delete user '{user_id}' with active book loans."
                )
            del db.users[user_id]
            return True

    @staticmethod
    def add_book(book_id, title, author, isbn, total_copies=1):
        record = Book(book_id, title, author, isbn, total_copies).to_dict()
        with db.lock:
            book_id = record["book_id"]
            if book_id in db.books:
                raise ValueError(f"Book with ID '{book_id}' already exists.")
            db.books[book_id] = record
            return record.copy()

    @staticmethod
    def get_book(book_id):
        book_id = required_id(book_id, "book_id")
        with db.lock:
            book = db.books.get(book_id)
            return book.copy() if book else None

    @staticmethod
    def search_books(query=""):
        if not isinstance(query, str):
            raise ValueError("Search query must be text.")
        q = query.lower().strip()
        with db.lock:
            return [
                book.copy()
                for book in db.books.values()
                if not q or any(
                    q in book[field].lower()
                    for field in ("title", "author", "isbn", "book_id")
                )
            ]

    @staticmethod
    def borrow_book(user_id, book_id):
        user_id = required_id(user_id, "user_id")
        book_id = required_id(book_id, "book_id")
        with db.lock:
            user = db.users.get(user_id)
            book = db.books.get(book_id)

            if not user:
                raise ValueError(f"User '{user_id}' not registered.")
            if not book:
                raise ValueError(f"Book '{book_id}' not found in catalog.")

            max_quota = 5 if user["role"] == "Faculty" else 3
            if user["active_loans"] >= max_quota:
                raise ValueError(f"User loan quota exceeded (Max: {max_quota}).")
            if book["available_copies"] <= 0:
                raise ValueError("Book is currently out of stock.")

            loan = {
                "loan_id": f"L-{len(db.loans) + 1:04d}",
                "user_id": user_id,
                "book_id": book_id,
                "borrowed_at": datetime.now(timezone.utc).isoformat(),
                "status": "ACTIVE"
            }

            book["available_copies"] -= 1
            user["active_loans"] += 1
            db.loans.append(loan)
            return loan.copy()

    @staticmethod
    def return_book(user_id, book_id):
        user_id = required_id(user_id, "user_id")
        book_id = required_id(book_id, "book_id")
        with db.lock:
            user = db.users.get(user_id)
            book = db.books.get(book_id)
            if not user or not book:
                raise ValueError("Invalid user or book ID.")

            for loan in db.loans:
                if (
                    loan["user_id"] == user_id
                    and loan["book_id"] == book_id
                    and loan["status"] == "ACTIVE"
                ):
                    loan["status"] = "RETURNED"
                    loan["returned_at"] = datetime.now(timezone.utc).isoformat()
                    book["available_copies"] += 1
                    user["active_loans"] -= 1
                    return loan.copy()

            raise ValueError("No active loan found for this user and book.")
