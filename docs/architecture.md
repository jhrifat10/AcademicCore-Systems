# Architecture Overview

## Separation of concerns

- `frontend/` contains the existing static HTML/CSS/JavaScript interface.
- `backend/` contains the Django REST API, domain applications and application configuration.
- `docs/` contains project and technical documentation.

## Backend domains

- **accounts**: email-based custom users, JWT authentication and reusable role permissions.
- **students**: student profiles and academic-year/section enrollments, including roll numbers and section capacity.
- **teachers**: teacher profiles.
- **academics**: academic years, classes, sections and subjects.
- **attendance**: daily attendance records, teacher section access and attendance summaries.
- **fees**: class/year fee structures, student invoices, payment receipts, outstanding balances and collection reports.
- **examinations**: exam schedules, subject schedules, student marks, grade calculation and subject-wise result reports.\n- **dashboard**: read-only role-aware summary metrics for administrators, accountants, teachers and students.

## Data relationships

- A student can have one enrollment per academic year. Each enrollment belongs to a section and has a roll number unique within that section.
- A section belongs to one school class and one academic year and may have an assigned class teacher.
- An exam belongs to an academic year and school class. Exam subjects define their date, time, maximum marks and pass marks.
- An exam result belongs to one exam subject and one student. Results are accepted only for active students enrolled in the exam's class and academic year.
- Fee invoices are generated for an individual student against a fee structure and billing month. Payments are immutable ledger records linked to an invoice.

## Authorization

All API endpoints use JWT authentication by default. Admin and Super Admin manage core academic, student enrollment, examination and fee records. Teachers have scoped access to their assigned sections/subjects. Students can view only their own profile, enrollments, attendance, invoices, payments and examination results. Accountants can manage fee records and view fee reports.

## Integration approach

The frontend consumes JSON APIs from Django REST Framework. The login page obtains JWT access/refresh tokens; the dashboard calls the authenticated profile and role-aware summary endpoints. Access tokens are held in session storage by default (or local storage when Remember me is selected), and refresh tokens are used to renew expired access tokens. The local frontend origin must be included in `CORS_ALLOWED_ORIGINS`. Do not store passwords, secret keys or database credentials in frontend code.

## Current milestone

The repository has a working Django REST API structure with implemented authentication, student, teacher, academic, attendance, fee, examination and role-aware dashboard domains. GitHub Actions is configured to run Django checks, migration consistency checks and automated tests against PostgreSQL. JWT login and dashboard integration are implemented. The Students, Teachers, Attendance, Fees and Examinations page integrations, local runtime verification and production deployment remain future milestones.
