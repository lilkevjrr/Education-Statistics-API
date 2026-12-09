
import pytest
import pandas as pd

from fastapi.testclient import TestClient
from src.backend import database
from src.backend.main import app, clear_cache


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_education.db"
    csv_path = tmp_path / "test_data.csv"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "CSV_PATH", csv_path)

    data = pd.DataFrame([
        {
            "country": "Ghana",
            "country_code": "GHA",
            "year": 2020,
            "primary_total": 85.0,
            "primary_male": 86.0,
            "primary_female": 84.0,
            "secondary_total": 70.0,
            "secondary_male": 72.0,
            "secondary_female": 68.0,
            "primary_gender_gap": 2.0,
            "secondary_gender_gap": 4.0
        }
    ])

    data.to_csv(csv_path, index=False)

    clear_cache()
    database.initialize_database()
    database.load_data()

    yield db_path

    clear_cache()


@pytest.fixture
def client(test_db):
    with TestClient(app) as test_client:
        yield test_client
