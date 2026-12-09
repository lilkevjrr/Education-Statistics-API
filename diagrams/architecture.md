# Application Architecture

```mermaid
flowchart TD
    A[World Bank API] --> B[Python Data Collection]
    B --> C[CSV Dataset]
    C --> D[SQLite Database]
    D <--> E[FastAPI Backend]
    E <--> F[Streamlit Dashboard]
    F --> G[User]
```
