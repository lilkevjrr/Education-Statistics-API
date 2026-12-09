
import requests
import pandas as pd
from pathlib import Path

BASE_URL = "https://api.worldbank.org/v2"

INDICATORS = {
    "primary_total": "SE.PRM.CMPT.ZS",
    "primary_male": "SE.PRM.CMPT.MA.ZS",
    "primary_female": "SE.PRM.CMPT.FE.ZS",
    "secondary_total": "SE.SEC.CMPT.LO.ZS",
    "secondary_male": "SE.SEC.CMPT.LO.MA.ZS",
    "secondary_female": "SE.SEC.CMPT.LO.FE.ZS"
}


def fetch_data(endpoint, params):
    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        params=params,
        timeout=90
    )
    response.raise_for_status()
    result = response.json()

    if len(result) < 2 or not result[1]:
        raise ValueError(f"No data returned for {endpoint}")

    return result[1]


def download_data():
    countries = fetch_data(
        "country",
        {"format": "json", "per_page": 400}
    )

    valid_countries = {
        country["id"]
        for country in countries
        if country["region"]["value"] != "Aggregates"
    }

    records = {}

    for name, indicator in INDICATORS.items():
        print(f"Downloading {name}...")

        data = fetch_data(
            f"country/all/indicator/{indicator}",
            {
                "format": "json",
                "date": "2000:2024",
                "per_page": 20000
            }
        )

        for item in data:
            code = item["countryiso3code"]

            if code not in valid_countries:
                continue

            key = (code, item["date"])

            if key not in records:
                records[key] = {
                    "country": item["country"]["value"],
                    "country_code": code,
                    "year": int(item["date"])
                }

            records[key][name] = item["value"]

    df = pd.DataFrame(records.values())

    df = df.dropna(
        subset=list(INDICATORS),
        how="all"
    )

    df = df.sort_values(["country", "year"])

    df["primary_gender_gap"] = (
        df["primary_male"] - df["primary_female"]
    )

    df["secondary_gender_gap"] = (
        df["secondary_male"] - df["secondary_female"]
    )

    Path("data").mkdir(exist_ok=True)

    df.to_csv("data/completion_rates.csv", index=False)

    print("\nDataset downloaded successfully!")
    print(f"Total records: {len(df)}")
    print(f"Total countries: {df['country'].nunique()}")

    print("\nDataset preview:")
    print(df.head())

    print("\nMissing values:")
    print(df.isnull().sum())


if __name__ == "__main__":
    download_data()
