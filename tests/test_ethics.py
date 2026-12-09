
import pandas as pd
import pytest

from src.backend import ethics


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "country": ["Ghana", "Ghana", "Japan"],
        "country_code": ["GHA", "GHA", "JPN"],
        "year": [2020, 2021, 2020],
        "primary_male": [85.0, None, 98.0],
        "primary_female": [83.0, 84.0, 99.0],
        "secondary_male": [70.0, 71.0, None],
        "secondary_female": [68.0, 69.0, 95.0]
    })


def test_privacy_validation(sample_data):
    assert ethics.validate_privacy(sample_data)


def test_sensitive_column(sample_data):
    sample_data["email"] = "test@example.com"

    assert not ethics.validate_privacy(sample_data)


def test_missing_data(sample_data):
    result = ethics.analyze_missing_data(sample_data)

    assert result["primary_male"] == 33.33
    assert result["country"] == 0.0


def test_representation(sample_data):
    result = ethics.analyze_representation(sample_data)

    assert result["Ghana"] == 2
    assert result["Japan"] == 1


def test_primary_gender_matching(sample_data):
    result = ethics.matched_gender_data(
        sample_data, "primary"
    )

    assert len(result) == 2
    assert result["primary_male"].notna().all()
    assert result["primary_female"].notna().all()


def test_secondary_gender_matching(sample_data):
    result = ethics.matched_gender_data(
        sample_data, "secondary"
    )

    assert len(result) == 2


def test_original_data_preserved(sample_data):
    ethics.matched_gender_data(sample_data, "primary")

    assert len(sample_data) == 3
    assert sample_data["primary_male"].isna().sum() == 1


def test_ethics_report(sample_data, tmp_path,
                       monkeypatch, capsys):
    path = tmp_path / "ethics_data.csv"
    sample_data.to_csv(path, index=False)

    monkeypatch.setattr(ethics, "CSV_PATH", path)

    ethics.main()

    output = capsys.readouterr().out

    assert "ETHICAL DATA VALIDATION" in output
    assert "Bias mitigation" in output
    assert "Missing values preserved" in output
