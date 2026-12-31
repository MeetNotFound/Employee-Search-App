def test_list_all_employees(client):
    response = client.get("/employees")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert len(body["items"]) == 4
    assert {"items", "total", "limit", "offset"} <= body.keys()


def test_search_by_name(client):
    response = client.get("/employees", params={"search": "rahul"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert all("rahul" in item["name"].lower() for item in body["items"])


def test_search_is_case_insensitive(client):
    response = client.get("/employees", params={"search": "RAHUL"})

    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_search_by_department(client):
    response = client.get("/employees", params={"search": "engineering"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert all(item["department"] == "Engineering" for item in body["items"])


def test_search_matches_name_or_department(client):
    response = client.get("/employees", params={"search": "sales"})

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_no_matches_returns_empty_list(client):
    response = client.get("/employees", params={"search": "zzzz"})

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0


def test_empty_search_returns_400(client):
    response = client.get("/employees", params={"search": "   "})

    assert response.status_code == 400
    assert response.json()["code"] == "empty_search"


def test_invalid_limit_returns_422(client):
    response = client.get("/employees", params={"limit": 0})

    assert response.status_code == 422


def test_invalid_offset_returns_422(client):
    response = client.get("/employees", params={"offset": -1})

    assert response.status_code == 422


def test_pagination(client):
    response = client.get("/employees", params={"limit": 2, "offset": 2})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert len(body["items"]) == 2
    assert body["limit"] == 2
    assert body["offset"] == 2
