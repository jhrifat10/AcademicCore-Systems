# AcademicCore Systems

A School Management System with a legacy HTML/CSS/JavaScript frontend and a Django REST Framework backend.

## Architecture

```text
AcademicCore-Systems/
├── frontend/                 # Existing static UI (preserved)
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── teachers.html
│   ├── attendance.html
│   ├── settings.html
│   └── assets/
│       ├── css/style.css
│       └── js/app.js
├── backend/                  # Django API
│   ├── config/
│   ├── apps/
│   ├── manage.py
│   └── requirements.txt
├── docs/
├── .env.example
├── .gitignore
└── README.md
```

## Technology

- Frontend: HTML5, CSS3, JavaScript (ES6), Bootstrap 5 and existing CDN libraries.
- Backend: Python, Django, Django REST Framework.
- Database: PostgreSQL (environment-configured).
- Authentication: JWT via Simple JWT.

## Frontend

Open `frontend/login.html` directly or serve the `frontend/` directory with VS Code Live Server. The current UI still uses demo/in-memory data; API integration is a later development step.

## Backend setup

Requirements: Python 3.11+ and PostgreSQL.

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r backend/requirements.txt`.
3. Copy `.env.example` to `.env` and configure database credentials.
4. From the repository root run: `python backend/manage.py check`.
5. Run migrations and start the API after database configuration: `python backend/manage.py migrate` then `python backend/manage.py runserver`.

The backend is an initial scaffold. Domain models, API endpoints, JWT login flow, and frontend integration have not yet been implemented.

## Security

Never commit `.env`, database credentials, secret keys, or production data. Use `.env.example` only for placeholder configuration.
