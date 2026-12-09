
import pandas as pd

from src.backend import database


def test_database_exists(test_db):
    assert test_db.exists()


def test_database_connection(test_db):
    connection = database.get_connection()

    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM completion_rates"
        ).fetchone()

        assert result[0] == 1

    finally:
        connection.close()


def test_database_indexes(test_db):
    connection = database.get_connection()

    try:
        indexes = connection.execute(
            "PRAGMA index_list(completion_rates)"
        ).fetchall()

        names = [index["name"] for index in indexes]

        assert "idx_country" in names
        assert "idx_year" in names

    finally:
        connection.close()


def test_duplicate_loading(test_db):
    database.load_data()

    connection = database.get_connection()

    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM completion_rates"
        ).fetchone()[0]

        assert count == 1

    finally:
        connection.close()


def test_view_records(test_db, capsys):
    database.view_records()

    output = capsys.readouterr().out

    assert "Ghana" in output
    assert "Total database records: 1" in output


def test_large_dataset(test_db):
    df = pd.read_csv(database.CSV_PATH)

    records = []

    for number in range(200):
        for year in range(2000, 2025):
            record = df.iloc[0].to_dict()
            record["country"] = f"Test Country {number}"
            record["country_code"] = f"T{number:02X}"
            record["year"] = year
            records.append(record)

    connection = database.get_connection()

    try:
        pd.DataFrame(records).to_sql(
            "completion_rates",
            connection,
            if_exists="append",
            index=False
        )

        count = connection.execute(
            "SELECT COUNT(*) FROM completion_rates"
        ).fetchone()[0]

        assert count == 5001

    finally:
        connection.close()
