import pytest
from app.services.library_service import LibraryService as LS


def test_add_user_success():
    user = LS.add_user("U200", "Grace Hopper", "grace@example.com", "Faculty")
    assert user["user_id"] == "U200"
    assert user["name"] == "Grace Hopper"
    assert user["active_loans"] == 0


def test_add_duplicate_user():
    with pytest.raises(ValueError, match="already exists"):
        LS.add_user("U101", "Duplicate User", "test@example.com")


def test_delete_user_with_active_loans():
    LS.borrow_book("U101", "B001")
    with pytest.raises(ValueError, match="with active book loans"):
        LS.delete_user("U101")


def test_delete_user_success():
    assert LS.delete_user("U101") is True
    assert LS.get_user("U101") is None


def test_invalid_role():
    with pytest.raises(ValueError):
        LS.add_user("U300", "Test User", "test@example.com", "Invalid")


def test_missing_user():
    assert LS.get_user("UNKNOWN") is None


def test_missing_user_name():
    with pytest.raises(ValueError):
        LS.add_user("U300", "", "test@example.com")
