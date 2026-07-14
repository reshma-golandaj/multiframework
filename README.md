# ESG Compass � Multi-Framework Questionnaire Prototype

A proof-of-concept platform showing how one internal **Canonical Datapoint** can satisfy multiple ESG framework disclosures. Framework-specific datapoints map to one canonical record, therefore a report asks one question and stores one answer even when GRI, BRSR, and SASB all apply.

## Stack

- Django + Django REST Framework
- PostgreSQL-ready database configuration (SQLite is the zero-config local default)
- Django Templates + responsive HTML, CSS, and vanilla JavaScript

## Run locally

1. Create and activate a Python virtual environment, then install backend packages:

   ```powershell
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_esg
   python manage.py runserver
   ```

2. Open `http://127.0.0.1:8000` in a browser. No Node.js or frontend build step is required.

3. Open `http://127.0.0.1:8000` and sign in as `demo` / `demo123`.

## PostgreSQL

Set `DB_ENGINE=django.db.backends.postgresql`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT` before migrating. The included `psycopg` dependency supplies the driver.

## Core model relationships

```text
FrameworkDatapoint --1:1--> DatapointMapping --> CanonicalDatapoint <-- Answer
                                               ^                    ^
                                               |                    |
                                            Framework             Report
```

The seed command creates 20 canonical datapoints: eight common to all frameworks and four unique datapoints per framework. `Report.company` scopes all report access to the logged-in user's company profile.

## API endpoints

- `POST /api/auth/login/`, `POST /api/auth/logout/`, `GET /api/me/`
- `GET /api/frameworks/`
- `GET|POST /api/reports/`
- `GET /api/reports/:id/`
- `PUT /api/reports/:id/answers/`
- `POST /api/reports/:id/submit/`

Answers are upserted by `(report, canonical_datapoint)`, which prevents framework-level answer duplication.
