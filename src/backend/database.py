
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/education.db")
CSV_PATH = Path("data/completion_rates.csv")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    DB_PATH.parent.mkdir(exist_ok=True)

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS completion_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                country TEXT NOT NULL,
                country_code TEXT NOT NULL,
                year INTEGER NOT NULL,
                primary_total REAL,
                primary_male REAL,
                primary_female REAL,
                secondary_total REAL,
                secondary_male REAL,
                secondary_female REAL,
                primary_gender_gap REAL,
                secondary_gender_gap REAL,
                UNIQUE(country_code, year)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_country
            ON completion_rates(country)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_year
            ON completion_rates(year)
        """)

        connection.commit()

        print("Database initialized successfully.")

    finally:
        connection.close()


def load_data():
    df = pd.read_csv(CSV_PATH)
    connection = get_connection()

    try:
        count = connection.execute(
            "SELECT COUNT(*) FROM completion_rates"
        ).fetchone()[0]

        if count == 0:
            df.to_sql(
                "completion_rates",
                connection,
                if_exists="append",
                index=False
            )

            print(f"{len(df)} records inserted successfully.")

        else:
            print("Database already contains records.")

        connection.commit()

    finally:
        connection.close()


def view_records():
    connection = get_connection()

    try:
        records = connection.execute(
            "SELECT * FROM completion_rates LIMIT 5"
        ).fetchall()

        for record in records:
            print(dict(record))

        total = connection.execute(
            "SELECT COUNT(*) FROM completion_rates"
        ).fetchone()[0]

        print(f"\nTotal database records: {total}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    load_data()
    view_records()
