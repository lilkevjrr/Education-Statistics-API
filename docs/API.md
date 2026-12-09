# API Documentation

The backend was developed using FastAPI and SQLite.

Base URL: http://localhost:8000
Swagger Documentation: http://localhost:8000/docs

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /records | Retrieve records |
| GET | /records/{id} | Retrieve one record |
| GET | /countries | Retrieve countries |
| GET | /summary | Retrieve statistics |
| POST | /records | Create a record |
| PUT | /records/{id} | Update a record |
| DELETE | /records/{id} | Delete a record |

## Error Handling

- 404: Record not found
- 409: Duplicate record
- 422: Invalid input

## Optimization

SQLite indexes are used for country and year.
Frequently requested results are cached.
The cache is cleared after database modifications.

## Testing

All 20 API tests passed successfully.
