
from unittest.mock import Mock

import pytest
import requests

from streamlit.testing.v1 import AppTest


DASHBOARD = str(
    __import__("pathlib").Path(__file__).resolve().parents[1] /
    "src/frontend/dashboard.py")


@pytest.fixture
def dashboard_data():
    return [
        {
            "id": 1,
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
        },
        {
            "id": 2,
            "country": "Ghana",
            "country_code": "GHA",
            "year": 2021,
            "primary_total": 87.0,
            "primary_male": 88.0,
            "primary_female": 86.0,
            "secondary_total": 72.0,
            "secondary_male": 74.0,
            "secondary_female": 70.0,
            "primary_gender_gap": 2.0,
            "secondary_gender_gap": 4.0
        }
    ]


@pytest.fixture
def dashboard(monkeypatch, dashboard_data):
    response = Mock()
    response.json.return_value = dashboard_data

    monkeypatch.setattr(
        requests, "get", lambda *args, **kwargs: response
    )

    return AppTest.from_file(
        DASHBOARD, default_timeout=30
    ).run()


def test_dashboard_loads(dashboard):
    assert len(dashboard.exception) == 0

    assert dashboard.title[0].value == (
        "Global Education Completion Rates"
    )


def test_dashboard_metrics(dashboard):
    assert dashboard.metric[0].value == "2"
    assert dashboard.metric[1].value == "1"


def test_dashboard_education_filter(dashboard):
    dashboard.sidebar.selectbox[0].select(
        "Lower Secondary"
    ).run()

    assert len(dashboard.exception) == 0
    assert dashboard.metric[2].value == "71.00%"


def test_dashboard_search(dashboard):
    dashboard.sidebar.text_input[0].set_value(
        "Unknown Country"
    ).run()

    assert len(dashboard.warning) > 0


def test_dashboard_year_filter(dashboard):
    dashboard.sidebar.slider[0].set_value(
        (2020, 2020)
    ).run()

    assert dashboard.metric[0].value == "1"


def test_dashboard_visualizations(dashboard):
    assert len(dashboard.get("plotly_chart")) == 4


def test_dashboard_api_failure(monkeypatch):
    def failed_request(*args, **kwargs):
        raise requests.ConnectionError("API unavailable")

    monkeypatch.setattr(
        requests, "get", failed_request
    )

    app = AppTest.from_file(
        DASHBOARD, default_timeout=30
    ).run()

    assert len(app.error) > 0


def test_dashboard_empty_data(monkeypatch):
    response = Mock()
    response.json.return_value = []

    monkeypatch.setattr(
        requests, "get", lambda *args, **kwargs: response
    )

    app = AppTest.from_file(
        DASHBOARD, default_timeout=30
    ).run()

    assert len(app.warning) > 0
