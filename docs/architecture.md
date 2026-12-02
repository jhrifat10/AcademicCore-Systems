# Architecture Overview

## Separation of concerns

- `frontend/` contains the existing static HTML/CSS/JavaScript interface.
- `backend/` contains the Django REST API and application configuration.
- `docs/` contains project and technical documentation.

## Planned backend domains

- accounts: users, roles, authentication and permissions
- students: student profiles and enrollment
- teachers: teacher profiles
- academics: classes, sections and subjects
- attendance: daily attendance records
- fees: fee structures and payment records

## Integration approach

The frontend will consume versioned JSON APIs from Django REST Framework. JWT access/refresh tokens will be introduced with the authentication implementation. Do not store passwords or sensitive credentials in frontend code or local storage.

## Current milestone

This commit establishes the repository layout and Django configuration scaffold. It does not yet implement domain models, migrations, CRUD endpoints, production CORS policy, or a working frontend login integration.
