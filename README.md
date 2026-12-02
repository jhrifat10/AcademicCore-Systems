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
├── backend/
│   ├── config/               # Django project settings and URLs
│   ├── apps/accounts/        # Users, JWT authentication and role permissions
│   ├── apps/                 # Future school-domain apps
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
- Authentication: email-based custom user model and JWT via Simple JWT.

## Frontend

Open `frontend/login.html` directly or serve the `frontend/` directory with VS Code Live Server. The current UI still uses demo/in-memory data; API integration is a later development step.

## Backend setup

Requirements: Python 3.11+ and PostgreSQL.

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r backend/requirements.txt`.
3. Copy `.env.example` to `.env` and configure database credentials.
4. From the repository root run: `python backend/manage.py check`.
5. Apply database migrations: `python backend/manage.py migrate`.
6. Create the first administrator: `python backend/manage.py createsuperuser`.
7. Start the API: `python backend/manage.py runserver`.

## Authentication API

All API endpoints except the health check and token endpoints require a valid JWT by default.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health/` | API health check |
| POST | `/api/auth/token/` | Obtain access and refresh tokens using email and password |
| POST | `/api/auth/token/refresh/` | Refresh an access token |
| GET | `/api/auth/me/` | Return the authenticated user's profile |

Example token request:

```json
{
  "email": "admin@example.com",
  "password": "your-password"
}
```

User roles: `super_admin`, `admin`, `teacher`, `student`, and `accountant`. Public self-registration is intentionally not enabled; user accounts should currently be created by an administrator.

## Role-based access control

Reusable DRF permission classes are available in `apps.accounts.permissions`:

| Permission class | Allowed role(s) |
| --- | --- |
| `IsSuperAdmin` | Super Admin |
| `IsAdminOrSuperAdmin` | Admin, Super Admin |
| `IsTeacher` | Teacher |
| `IsStudent` | Student |
| `IsAccountant` | Accountant |
| `IsSchoolStaff` | Admin, Super Admin, Teacher, Accountant |

Django superusers bypass these role checks. Apply the appropriate permission to each API view, for example:

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminOrSuperAdmin


class ExampleAdminView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrSuperAdmin]
```

These permission classes are reusable building blocks. They do not automatically protect future endpoints; each endpoint must explicitly select the appropriate permission class. Object-level rules (such as a student accessing only their own records) will be added with the related domain APIs.

## Current implementation status

- [x] Frontend/backend project structure
- [x] Custom email-based user model and initial migration
- [x] Role field and Django Admin user management
- [x] JWT obtain/refresh endpoints and authenticated profile endpoint
- [x] Reusable role-based permission classes and permission tests
- [ ] School-domain models and role-protected CRUD APIs
- [ ] PostgreSQL migration and runtime verification
- [ ] Frontend-to-backend API integration

## Security

Never commit `.env`, database credentials, secret keys, or production data. Use `.env.example` only for placeholder configuration. Change the development secret key before deployment.
