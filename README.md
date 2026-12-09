# Global Education Completion Rates Dashboard

**Developer:** Kevin Gillespie Jr.
**University:** Clark Atlanta University
**Project:** Capstone

## Project Overview

For this project, I created a full-stack application that allows users to view and compare education completion rates across different countries. The purpose of this project is to identify differences in primary and lower secondary education completion rates, including differences between male and female students.

The application uses FastAPI for the backend, SQLite for storing data, and Streamlit for the frontend.

## Dataset

The dataset was collected directly from the World Bank.

- 3,528 records
- 195 countries
- Years 2000–2024
- Primary and lower secondary completion rates
- Male and female completion rates
- Gender completion gaps

Source: [https://data.worldbank.org/](https://data.worldbank.org/)

## Technologies Used

- Python
- FastAPI
- SQLite
- Streamlit
- Pandas
- Plotly
- Pytest
- Flake8
- GitHub Actions

## Application Architecture

The World Bank dataset is collected and stored in a CSV file. The CSV data is then loaded into SQLite. FastAPI retrieves and manages the information stored in the database. Streamlit communicates with the API and displays the information through interactive charts and tables.

## Installation

Clone the repository:

```bash
git clone https://github.com/lilkevjrr/Education-Statistics-API.git
cd Education-Statistics-API
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download the dataset and initialize the database:

```bash
python download_data.py
python -m src.backend.database
```

## Running the Application

Start the FastAPI server:

```bash
python -m uvicorn src.backend.main:app --reload
```

In a separate terminal, activate the virtual environment and start Streamlit:

```bash
python -m streamlit run src/frontend/dashboard.py
```

Backend: [http://localhost:8000](http://localhost:8000)

API Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)

Dashboard: [http://localhost:8501](http://localhost:8501)

## API Endpoints

| Method | Endpoint      | Description                 |
| ------ | ------------- | --------------------------- |
| GET    | /             | API welcome message         |
| GET    | /records      | Retrieve education records  |
| GET    | /records/{id} | Retrieve a specific record  |
| GET    | /countries    | Retrieve country names      |
| GET    | /summary      | Retrieve dataset statistics |
| POST   | /records      | Create a record             |
| PUT    | /records/{id} | Update a record             |
| DELETE | /records/{id} | Delete a record             |

Example requests:

```bash
curl http://localhost:8000/summary
curl "http://localhost:8000/records?country=Ghana"
curl "http://localhost:8000/records?year=2020"
```

## Dashboard Features

- Country selection
- Year range filtering
- Country search
- Education level selection
- Completion rate trends
- Country comparisons
- Gender comparisons
- Gender gap analysis
- CSV data export

## Database Optimization

SQLite indexes are used for country and year queries. Frequently requested API results are cached to reduce repeated database queries. The cache is cleared whenever records are created, updated or deleted.

## Ethical Considerations

The dataset contains aggregate country-level education statistics rather than individual student information.

Missing values are preserved instead of being replaced with zeros. Gender comparisons only use records containing both male and female completion rates.

The analysis also identifies differences in reporting coverage between countries. Completion rates above 100% are preserved because the World Bank indicator uses a gross completion proxy.

## Testing and Code Quality

Verified local results:

- 42 automated tests passed
- 98.53% code coverage
- Zero Flake8 violations

Run the tests:

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=90
```

Check code quality:

```bash
python -m flake8 src tests download_data.py
```

A GitHub Actions workflow is configured to run automated tests and code quality checks.

## Deployment Status

The application currently runs locally. I experienced difficulties connecting Google Cloud Storage, so the live demonstration will use the local application. Cloud storage integration and deployment have not been verified.

## AI Disclosure

ChatGPT was used to assist with code development, debugging, project organization, documentation and presentation preparation. I am responsible for reviewing, testing, understanding and demonstrating the application.
