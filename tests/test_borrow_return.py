import pytest
from app.services.library_service import LibraryService as LS


def test_borrow_return_lifecycle():
    before = LS.get_book("B001")["available_copies"]

    loan = LS.borrow_book("U101", "B001")
    assert loan["status"] == "ACTIVE"
    assert LS.get_book("B001")["available_copies"] == before - 1
    assert LS.get_user("U101")["active_loans"] == 1

    returned = LS.return_book("U101", "B001")
    assert returned["status"] == "RETURNED"
    assert LS.get_book("B001")["available_copies"] == before
    assert LS.get_user("U101")["active_loans"] == 0


def test_student_quota():
    for _ in range(3):
        LS.borrow_book("U101", "B001")

    with pytest.raises(ValueError, match="quota exceeded"):
        LS.borrow_book("U101", "B002")


def test_faculty_quota():
    for _ in range(5):
        LS.borrow_book("U102", "B001")

    with pytest.raises(ValueError, match="quota exceeded"):
        LS.borrow_book("U102", "B002")


def test_out_of_stock():
    LS.add_book("B003", "Limited Book", "Author", "123", 1)
    LS.borrow_book("U101", "B003")

    with pytest.raises(ValueError, match="out of stock"):
        LS.borrow_book("U102", "B003")


def test_unregistered_user():
    with pytest.raises(ValueError):
        LS.borrow_book("UNKNOWN", "B001")


def test_invalid_book():
    with pytest.raises(ValueError):
        LS.borrow_book("U101", "UNKNOWN")


def test_return_without_loan():
    with pytest.raises(ValueError, match="No active loan"):
        LS.return_book("U101", "B001")


def test_invalid_return():
    with pytest.raises(ValueError):
        LS.return_book("UNKNOWN", "B001")
