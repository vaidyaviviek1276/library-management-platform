def test_healthcheck_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "UP"


def test_api_list_books(client):
    response = client.get("/api/books")
    assert response.status_code == 200
    assert response.get_json()["count"] == 2


def test_api_register_user(client):
    response = client.post("/api/users", json={
        "user_id": "U300",
        "name": "Test Student",
        "email": "test@example.com"
    })

    assert response.status_code == 201
    assert client.get("/api/users/U300").status_code == 200


def test_api_add_book(client):
    response = client.post("/api/books", json={
        "book_id": "B003",
        "title": "Python",
        "author": "Author",
        "isbn": "12345",
        "total_copies": 4
    })

    assert response.status_code == 201


def test_api_borrow_endpoint(client):
    response = client.post("/api/borrow", json={
        "user_id": "U101",
        "book_id": "B001"
    })

    assert response.status_code == 200
    assert response.get_json()["loan"]["status"] == "ACTIVE"


def test_api_return_endpoint(client):
    data = {"user_id": "U101", "book_id": "B001"}

    assert client.post("/api/borrow", json=data).status_code == 200

    response = client.post("/api/return", json=data)
    assert response.status_code == 200
    assert response.get_json()["loan"]["status"] == "RETURNED"


def test_api_user_not_found(client):
    assert client.get("/api/users/UNKNOWN").status_code == 404


def test_api_invalid_request(client):
    assert client.post("/api/users", json=[]).status_code == 400


def test_api_duplicate_user(client):
    response = client.post("/api/users", json={
        "user_id": "U101",
        "name": "Duplicate",
        "email": "test@example.com"
    })
    assert response.status_code == 400
