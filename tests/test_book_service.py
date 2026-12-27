import pytest
from app.services.library_service import LibraryService as LS


def test_add_book_success():
    book = LS.add_book("B003", "Python", "Author", "12345", 4)
    assert book["available_copies"] == 4
    assert book["total_copies"] == 4


def test_duplicate_book():
    with pytest.raises(ValueError, match="already exists"):
        LS.add_book("B001", "Duplicate", "Author", "12345", 1)


@pytest.mark.parametrize("copies", [0, -1, True, 1.5, "2"])
def test_invalid_book_copies(copies):
    with pytest.raises(ValueError):
        LS.add_book("B003", "Test Book", "Author", "123", copies)


def test_search_books():
    results = LS.search_books("DevOps")
    assert len(results) == 1
    assert results[0]["book_id"] == "B001"


def test_list_all_books():
    assert len(LS.search_books()) == 2


def test_missing_book():
    assert LS.get_book("UNKNOWN") is None


def test_missing_book_title():
    with pytest.raises(ValueError):
        LS.add_book("B003", "", "Author", "12345")
