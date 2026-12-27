from threading import RLock
from app.models.book import Book
from app.models.user import User


class Database:
    def __init__(self):
        self.lock = RLock()
        self.users = {}
        self.books = {}
        self.loans = []
        self.reset()

    def reset(self):
        with self.lock:
            self.users.clear()
            self.books.clear()
            self.loans.clear()

            for user in (
                User("U101", "Alice Johnson", "alice@university.edu"),
                User("U102", "Dr. Robert Smith",
                     "robert.smith@university.edu", "Faculty"),
            ):
                self.users[user.user_id] = user.to_dict()

            for book in (
                Book("B001", "Cloud Native DevOps Architecture",
                     "Linus Torvalds", "978-0134685991", 5),
                Book("B002", "Continuous Delivery Principles",
                     "Jez Humble & David Farley", "978-0321601919", 3),
            ):
                self.books[book.book_id] = book.to_dict()


db = Database()
