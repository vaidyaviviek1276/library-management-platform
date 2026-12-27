from flask import Blueprint, request, jsonify
from app.services.library_service import LibraryService


api_bp = Blueprint("api", __name__)


def json_data():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("A valid JSON object is required.")
    return data


@api_bp.errorhandler(ValueError)
def handle_validation_error(error):
    return jsonify({"error": str(error)}), 400


@api_bp.get("/health")
def healthcheck():
    return jsonify({
        "status": "UP",
        "service": "Enterprise Smart Library Management Platform",
        "version": "1.0.0"
    }), 200


@api_bp.post("/users")
def register_user():
    data = json_data()

    user = LibraryService.add_user(
        user_id=data.get("user_id"),
        name=data.get("name"),
        email=data.get("email"),
        role=data.get("role", "Student")
    )

    return jsonify({
        "message": "User registered successfully",
        "user": user
    }), 201


@api_bp.get("/users/<user_id>")
def get_user(user_id):
    user = LibraryService.get_user(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify(user), 200


@api_bp.get("/books")
def list_books():
    query = request.args.get("q", "")
    books = LibraryService.search_books(query)

    return jsonify({
        "count": len(books),
        "books": books
    }), 200


@api_bp.post("/books")
def add_book():
    data = json_data()

    book = LibraryService.add_book(
        book_id=data.get("book_id"),
        title=data.get("title"),
        author=data.get("author"),
        isbn=data.get("isbn"),
        total_copies=data.get("total_copies", 1)
    )

    return jsonify({
        "message": "Book added successfully",
        "book": book
    }), 201


@api_bp.post("/borrow")
def borrow_book():
    data = json_data()

    loan = LibraryService.borrow_book(
        user_id=data.get("user_id"),
        book_id=data.get("book_id")
    )

    return jsonify({
        "message": "Book checked out successfully",
        "loan": loan
    }), 200


@api_bp.post("/return")
def return_book():
    data = json_data()

    loan = LibraryService.return_book(
        user_id=data.get("user_id"),
        book_id=data.get("book_id")
    )

    return jsonify({
        "message": "Book returned successfully",
        "loan": loan
    }), 200
