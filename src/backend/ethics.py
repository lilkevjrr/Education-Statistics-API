
import pandas as pd

from src.backend.database import CSV_PATH


def validate_privacy(df):
    allowed_columns = {
        "country", "country_code", "year",
        "primary_total", "primary_male",
        "primary_female", "secondary_total",
        "secondary_male", "secondary_female",
        "primary_gender_gap", "secondary_gender_gap"
    }

    return set(df.columns).issubset(allowed_columns)


def analyze_missing_data(df):
    return (df.isnull().mean() * 100).round(2)


def analyze_representation(df):
    return df.groupby("country")["year"].nunique()


def matched_gender_data(df, level):
    return df.dropna(
        subset=[f"{level}_male", f"{level}_female"]
    ).copy()


def main():
    df = pd.read_csv(CSV_PATH)

    print("ETHICAL DATA VALIDATION")
    print("-" * 40)

    print("\nPrivacy schema validation:")
    print(validate_privacy(df))

    print("\nMissing data percentages:")
    print(analyze_missing_data(df))

    representation = analyze_representation(df)

    print("\nCountry representation:")
    print("Minimum years:", representation.min())
    print("Maximum years:", representation.max())
    print("Average years:", round(representation.mean(), 2))

    primary = matched_gender_data(df, "primary")
    secondary = matched_gender_data(df, "secondary")

    print("\nBias mitigation:")
    print("Original records:", len(df))
    print("Matched primary records:", len(primary))
    print("Matched secondary records:", len(secondary))

    print("\nMissing values preserved.")
    print("Gender comparisons use matched observations.")


if __name__ == "__main__":
    main()
