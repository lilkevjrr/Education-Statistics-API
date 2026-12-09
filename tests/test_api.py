
def sample_record():
    return {
        "country": "United States",
        "country_code": "USA",
        "year": 2021,
        "primary_total": 95.0,
        "primary_male": 96.0,
        "primary_female": 94.0,
        "secondary_total": 90.0,
        "secondary_male": 91.0,
        "secondary_female": 89.0
    }


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_get_records(client):
    response = client.get("/records")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_filter_country(client):
    response = client.get("/records?country=Ghana")
    assert response.status_code == 200
    assert response.json()[0]["country"] == "Ghana"


def test_filter_year(client):
    response = client.get("/records?year=2020")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_empty_results(client):
    response = client.get("/records?country=Unknown")
    assert response.status_code == 200
    assert response.json() == []


def test_get_countries(client):
    response = client.get("/countries")
    assert response.status_code == 200
    assert "Ghana" in response.json()


def test_summary(client):
    response = client.get("/summary")
    assert response.status_code == 200
    assert response.json()["total_records"] == 1


def test_get_record(client):
    response = client.get("/records/1")
    assert response.status_code == 200
    assert response.json()["country"] == "Ghana"


def test_record_not_found(client):
    response = client.get("/records/99999")
    assert response.status_code == 404


def test_create_record(client):
    response = client.post(
        "/records", json=sample_record()
    )
    assert response.status_code == 201

    record_id = response.json()["id"]
    record = client.get(f"/records/{record_id}").json()

    assert record["country"] == "United States"
    assert record["primary_gender_gap"] == 2.0


def test_duplicate_record(client):
    client.post("/records", json=sample_record())

    response = client.post(
        "/records", json=sample_record()
    )
    assert response.status_code == 409


def test_invalid_year(client):
    data = sample_record()
    data["year"] = 1900

    response = client.post("/records", json=data)
    assert response.status_code == 422


def test_negative_completion(client):
    data = sample_record()
    data["primary_total"] = -10

    response = client.post("/records", json=data)
    assert response.status_code == 422


def test_missing_gender_values(client):
    data = sample_record()
    data["primary_male"] = None

    response = client.post("/records", json=data)
    assert response.status_code == 201

    record_id = response.json()["id"]
    record = client.get(f"/records/{record_id}").json()

    assert record["primary_gender_gap"] is None


def test_update_record(client):
    data = sample_record()

    response = client.put("/records/1", json=data)
    assert response.status_code == 200

    record = client.get("/records/1").json()
    assert record["country"] == "United States"


def test_update_not_found(client):
    response = client.put(
        "/records/99999", json=sample_record()
    )
    assert response.status_code == 404


def test_update_duplicate(client):
    response = client.post(
        "/records", json=sample_record()
    )
    assert response.status_code == 201

    response = client.put(
        "/records/1", json=sample_record()
    )
    assert response.status_code == 409


def test_delete_record(client):
    response = client.delete("/records/1")
    assert response.status_code == 200

    response = client.get("/records/1")
    assert response.status_code == 404


def test_delete_not_found(client):
    response = client.delete("/records/99999")
    assert response.status_code == 404


def test_cache_invalidation(client):
    assert client.get("/summary").json()["total_records"] == 1
    assert len(client.get("/records").json()) == 1
    assert client.get("/countries").json() == ["Ghana"]

    client.post("/records", json=sample_record())

    assert client.get("/summary").json()["total_records"] == 2
    assert len(client.get("/records").json()) == 2
    assert "United States" in client.get("/countries").json()

    client.delete("/records/1")

    assert client.get("/summary").json()["total_records"] == 1
    assert len(client.get("/records").json()) == 1
    assert "Ghana" not in client.get("/countries").json()
