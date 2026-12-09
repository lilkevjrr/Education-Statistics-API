
import sqlite3
from functools import lru_cache
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from src.backend.database import get_connection

app = FastAPI(
    title="Education Statistics API",
    description="Global Education Completion Rates",
    version="1.0"
)


class EducationRecord(BaseModel):
    country: str = Field(min_length=1)
    country_code: str = Field(min_length=3, max_length=3)
    year: int = Field(ge=2000, le=2024)

    primary_total: Optional[float] = Field(default=None, ge=0)
    primary_male: Optional[float] = Field(default=None, ge=0)
    primary_female: Optional[float] = Field(default=None, ge=0)

    secondary_total: Optional[float] = Field(default=None, ge=0)
    secondary_male: Optional[float] = Field(default=None, ge=0)
    secondary_female: Optional[float] = Field(default=None, ge=0)


def prepare_record(record):
    data = record.model_dump()

    for level in ["primary", "secondary"]:
        male = data[f"{level}_male"]
        female = data[f"{level}_female"]

        if male is not None and female is not None:
            data[f"{level}_gender_gap"] = male - female
        else:
            data[f"{level}_gender_gap"] = None

    return data


def clear_cache():
    get_records.cache_clear()
    get_countries.cache_clear()
    get_summary.cache_clear()


@app.get("/")
def home():
    return {"message": "Welcome to the Education Statistics API"}


@app.get("/records")
@lru_cache(maxsize=128)
def get_records(
    country: Optional[str] = None,
    year: Optional[int] = None
):
    connection = get_connection()

    query = "SELECT * FROM completion_rates WHERE 1=1"
    parameters = []

    if country:
        query += " AND country LIKE ?"
        parameters.append(f"%{country}%")

    if year is not None:
        query += " AND year = ?"
        parameters.append(year)

    query += " ORDER BY country, year"

    try:
        records = connection.execute(
            query, parameters
        ).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


@app.get("/countries")
@lru_cache(maxsize=1)
def get_countries():
    connection = get_connection()

    try:
        records = connection.execute(
            "SELECT DISTINCT country "
            "FROM completion_rates ORDER BY country"
        ).fetchall()

        return [record["country"] for record in records]

    finally:
        connection.close()


@app.get("/summary")
@lru_cache(maxsize=1)
def get_summary():
    connection = get_connection()

    try:
        summary = connection.execute("""
            SELECT
                COUNT(*) AS total_records,
                COUNT(DISTINCT country_code) AS total_countries,
                MIN(year) AS first_year,
                MAX(year) AS last_year,
                AVG(primary_total) AS average_primary,
                AVG(secondary_total) AS average_secondary
            FROM completion_rates
        """).fetchone()

        return dict(summary)

    finally:
        connection.close()


@app.get("/records/{record_id}")
def get_record(record_id: int):
    connection = get_connection()

    try:
        record = connection.execute(
            "SELECT * FROM completion_rates WHERE id = ?",
            (record_id,)
        ).fetchone()

        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Record not found"
            )

        return dict(record)

    finally:
        connection.close()


@app.post("/records", status_code=201)
def create_record(record: EducationRecord):
    connection = get_connection()
    data = prepare_record(record)

    columns = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))

    try:
        cursor = connection.execute(
            f"INSERT INTO completion_rates "
            f"({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )

        connection.commit()
        clear_cache()

        return {
            "message": "Record created successfully",
            "id": cursor.lastrowid
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Country and year already exist"
        )

    finally:
        connection.close()


@app.put("/records/{record_id}")
def update_record(record_id: int, record: EducationRecord):
    connection = get_connection()
    data = prepare_record(record)

    fields = ", ".join(
        [f"{column} = ?" for column in data]
    )

    try:
        cursor = connection.execute(
            f"UPDATE completion_rates SET {fields} WHERE id = ?",
            tuple(data.values()) + (record_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Record not found"
            )

        connection.commit()
        clear_cache()

        return {"message": "Record updated successfully"}

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Country and year already exist"
        )

    finally:
        connection.close()


@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM completion_rates WHERE id = ?",
            (record_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Record not found"
            )

        connection.commit()
        clear_cache()

        return {"message": "Record deleted successfully"}

    finally:
        connection.close()
