# Deployment Documentation

## Local Deployment

Install dependencies:

pip install -r requirements.txt

Initialize the dataset and database:

python download_data.py
python -m src.backend.database

Start FastAPI:

python -m uvicorn src.backend.main:app --reload

Start Streamlit in a separate terminal:

python -m streamlit run src/frontend/dashboard.py

## Continuous Integration

GitHub Actions is configured to run Pytest and Flake8
and enforce a minimum code coverage of 90%.

Verified local results:

- 42 tests passed
- 98.53% code coverage
- Zero Flake8 violations

## Cloud Deployment Limitation

Google Cloud Storage could not be connected successfully.
The application is demonstrated locally while cloud
integration remains incomplete.

Live cloud deployment and remote CI execution have
not yet been verified.
