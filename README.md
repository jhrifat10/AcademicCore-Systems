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
│   ├── fees.html
│   ├── examinations.html
│   ├── settings.html
│   └── assets/
│       ├── css/style.css
│       └── js/app.js
├── backend/
│   ├── config/               # Django project settings and URLs
│   ├── apps/accounts/        # Users, JWT authentication and role permissions
│   ├── apps/students/        # Student records, CRUD API and access rules
│   ├── apps/teachers/        # Teacher records, CRUD API and access rules
│   ├── apps/                 # Additional domain apps
│   ├── manage.py
│   └── requirements.txt
├── docs/
├── .github/workflows/        # Automated backend checks
├── render.yaml               # Render frontend/API/PostgreSQL blueprint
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

Serve the `frontend/` directory with VS Code Live Server (default port `5500`) and run the Django API at `http://127.0.0.1:8000`. The Login page obtains JWT tokens from the backend and the Dashboard loads role-specific live metrics from `/api/dashboard/summary/`. Student, Teacher, Attendance, Fee and Examination pages now use authenticated Django REST APIs. The Settings page reads and saves account profile fields, password changes and notification preferences through authenticated APIs. The frontend selects the local API on localhost and the configured Render API host on deployed domains; `window.ACADEMICCORE_API_URL` can override it.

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

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health/` | API health check |
| POST | `/api/auth/token/` | Obtain access and refresh tokens using email and password |
| POST | `/api/auth/token/refresh/` | Refresh an access token |
| GET | `/api/auth/me/` | Return the authenticated user's basic profile |\n| GET/PATCH | `/api/auth/profile/` | Read/update profile and notification preferences (email and role are read-only) |\n| POST | `/api/auth/password/change/` | Change password after verifying the current password |
| POST | `/api/auth/password/reset/request/` | Send a time-limited password reset link by email |
| POST | `/api/auth/password/reset/confirm/` | Validate the reset token and set a new password |

Example token request:

```json
{
  "email": "admin@example.com",
  "password": "your-password"
}
```

User roles: `super_admin`, `admin`, `teacher`, `student`, and `accountant`. Public self-registration is intentionally not enabled; user accounts should currently be created by an administrator.

## Role-based access control

Reusable DRF permission classes are available in `apps.accounts.permissions`: `IsSuperAdmin`, `IsAdminOrSuperAdmin`, `IsTeacher`, `IsStudent`, `IsAccountant`, and `IsSchoolStaff`.

The student and teacher APIs additionally enforce object-level access:

- Admin and Super Admin: full create, read, update and delete access.
- Teacher: read student records; read only their own teacher profile.
- Student: read only their own student record.
- Other roles: no access to these APIs.

## Student API

All endpoints require JWT authentication.

| Method | Endpoint | Access |
| --- | --- | --- |
| GET | `/api/students/` | Admin, Teacher (all); Student (own record only) |
| POST | `/api/students/` | Admin |
| GET | `/api/students/{id}/` | Admin, Teacher; Student (own record only) |
| PUT/PATCH | `/api/students/{id}/` | Admin |
| DELETE | `/api/students/{id}/` | Admin |

Student fields: optional linked account, unique admission number, date of birth, gender, guardian details, address, admission date and status. The linked account must have the Student role.



## Student Enrollment API

Student records can be enrolled into a section for an academic year. An active student can have one enrollment per academic year, and each section has unique roll numbers and an enforced capacity.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET/POST | `/api/students/enrollments/` | List or create student enrollments |
| GET/PUT/PATCH/DELETE | `/api/students/enrollments/{id}/` | Enrollment details and maintenance |

Only Admin and Super Admin can create or modify enrollments. Students can view their own enrollment; Teachers can view enrollments in sections where they are assigned as class teacher.

## Teacher API

All endpoints require JWT authentication.

| Method | Endpoint | Access |
| --- | --- | --- |
| GET | `/api/teachers/` | Admin (all); Teacher (own record only) |
| POST | `/api/teachers/` | Admin |
| GET | `/api/teachers/{id}/` | Admin; Teacher (own record only) |
| PUT/PATCH | `/api/teachers/{id}/` | Admin |
| DELETE | `/api/teachers/{id}/` | Admin |

Teacher fields: optional linked account, independent teacher name, unique employee ID, designation, qualification, phone, hire date, employment status and address. The linked account must have the Teacher role.

## Academic Management API

All endpoints require JWT authentication. Authenticated users can read academic setup data; only Admin, Super Admin, and Django superusers can create, update, or delete records.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET/POST | `/api/academics/years/` | Academic year list/create |
| GET/PUT/PATCH/DELETE | `/api/academics/years/{id}/` | Academic year details |
| GET/POST | `/api/academics/classes/` | Class list/create |
| GET/PUT/PATCH/DELETE | `/api/academics/classes/{id}/` | Class details |
| GET/POST | `/api/academics/sections/` | Section list/create |
| GET/PUT/PATCH/DELETE | `/api/academics/sections/{id}/` | Section details |
| GET/POST | `/api/academics/subjects/` | Subject list/create |
| GET/PUT/PATCH/DELETE | `/api/academics/subjects/{id}/` | Subject details |

An academic year is unique and only one year can be marked current. A section belongs to one class and one academic year, has a capacity and can be assigned a class teacher. Subjects can be linked to multiple classes and teachers.

## Attendance API

All endpoints require JWT authentication.

| Method | Endpoint | Access |
| --- | --- | --- |
| GET/POST | `/api/attendance/` | Admin manages all; Teacher manages assigned sections; Student reads own records |
| GET | `/api/attendance/report/?date=YYYY-MM-DD&section={id}` | Daily status totals for Admin or the assigned Teacher |
| GET/PUT/PATCH/DELETE | `/api/attendance/{id}/` | Admin; assigned Teacher; Student read-only for own record |

Attendance statuses: `present`, `absent`, `late`, and `excused`. Each record links a student to a section and date, records the marking user, and prevents duplicate entries for the same student, section, and day. Attendance dates must fall within the section's academic year. List filters support `?section={id}`, `?date=YYYY-MM-DD`, and (for administrators) `?student={id}`.

Teachers can only record or update attendance and view reports for sections where they are assigned as class teacher. Students can only view their own attendance records. A student must have an active enrollment in the selected section before attendance can be recorded. Invalid section IDs and dates return HTTP 400 instead of a server error. Daily reports return total, present, absent, late and excused counts.



## Fee Management API

All endpoints require JWT authentication. Administrators and Accountants can manage fee structures and invoices and record payments. Teachers can read fee structures. Students can read active fee structures and only their own invoices and payment history.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET/POST | `/api/fees/structures/` | List/create class and academic-year fee structures |
| GET/PUT/PATCH/DELETE | `/api/fees/structures/{id}/` | Fee structure details and maintenance |
| GET/POST | `/api/fees/invoices/` | List or generate student invoices |
| GET/PUT/PATCH | `/api/fees/invoices/{id}/` | Invoice details and permitted updates |
| GET/POST | `/api/fees/payments/` | Payment history and payment recording |
| GET | `/api/fees/payments/{id}/` | Payment receipt details |
| GET | `/api/fees/reports/summary/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` | Collection, invoiced amount, outstanding balance and monthly collection summary |
| GET | `/api/fees/students/` | Minimal active-student lookup for authorized fee staff when generating invoices |

Fee structures support monthly tuition, admission, examination, transport and other fees. Monthly fee structures require a due day from 1 to 28. Invoice generation snapshots the structure amount, uses the first day of the billing month, and prevents duplicate invoices for the same student, fee structure and month. Payments support cash, bank transfer, mobile banking, card and other methods. Partial payments are supported, overpayments are rejected, and each successful payment receives a unique receipt number. Payment records are read-only after creation; invoice financial details cannot be changed after a payment has been recorded.

Empty transaction references are normalized to `null`. Invoice status is calculated as `unpaid`, `partial`, `overdue` or `paid`. List filters include `?student={id}`, `?billing_month=YYYY-MM-DD`, `?fee_structure={id}` and `?status=paid|partial|overdue|unpaid`. Payment history can be filtered by `?invoice={id}`.



## Examination Management API

All endpoints require JWT authentication. Admin and Super Admin manage exam schedules and subject schedules. Teachers can enter and update marks only for subjects assigned to their teacher profile. Students can read only their own results.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET/POST | `/api/exams/` | List or create examinations |
| GET/PUT/PATCH/DELETE | `/api/exams/{id}/` | Exam details and maintenance |
| GET/POST | `/api/exams/subjects/` | List or schedule exam subjects |
| GET/PUT/PATCH/DELETE | `/api/exams/subjects/{id}/` | Exam subject schedule details |
| GET/POST | `/api/exams/results/` | View or enter student marks |
| GET/PUT/PATCH/DELETE | `/api/exams/results/{id}/` | Result details and permitted updates |
| GET | `/api/exams/{id}/report/` | Subject-wise pass/fail, average, highest and lowest marks |
| GET | `/api/exams/students/?exam_subject={id}` | Student lookup scoped to the selected subject for Admin or assigned Teacher marks entry |

Exam subjects validate the exam date, subject-to-class assignment, maximum marks and pass marks. Result entry validates that the student has an active enrollment in the exam's class and academic year, prevents duplicate results, and rejects marks above the maximum. Percentage, grade, grade point and pass/fail status are calculated automatically. Exam results remain hidden from students until an administrator publishes the exam; administrators can publish or unpublish results from the exam list or Django Admin.

Grade scale: A+ (80–100, 5.00), A (70–79, 4.00), A- (60–69, 3.50), B (50–59, 3.00), C (40–49, 2.00), D (33–39, 1.00), F (below 33, 0.00). Pass/fail is determined by the subject's configured pass mark.



## Dashboard Summary API

All dashboard data is read from the PostgreSQL database; this endpoint is read-only and requires JWT authentication.

| Method | Endpoint | Access |
| --- | --- | --- |
| GET | `/api/dashboard/summary/` | Admin, Super Admin, Accountant, Teacher and Student |

The response is role-aware:
- **Admin/Super Admin:** active student/teacher/class/section totals, today's attendance breakdown and rate, current-month fee collection and outstanding balance, and upcoming exams.
- **Accountant:** current-month collections, payment count, outstanding invoice balance and active student/fee-structure totals.
- **Teacher:** assigned sections, enrolled students in assigned sections, assigned subjects, attendance for assigned sections today and upcoming exams for those classes.
- **Student:** own admission/class/section/roll details, attendance summary for the current month, own outstanding fee balance, recent results and upcoming exams for the enrolled class.

The endpoint does not expose other students' personal, fee or result records. Counts and financial values are calculated from live database records rather than frontend demo values.

## API pagination and login protection

List endpoints retain their legacy array response unless pagination is requested. Add `?page=1` to receive a paginated response with `count`, `next`, `previous` and `results`. The default page size is 50; `page_size` can be set up to 100. The frontend follows API pages when loading tables. Login is limited to 5 attempts per minute per client IP; password-reset requests are limited to 3 per hour and confirmation attempts to 10 per hour.

## Password reset email configuration

The forgot-password page sends a time-limited reset link. Configure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`, and `FRONTEND_BASE_URL` in the Render API service environment. Without `EMAIL_HOST`, local DEBUG mode uses the console backend for testing; production uses a dummy backend and does not deliver email or expose reset links in logs. Never commit SMTP credentials.

## Local checks and tests

From the repository root:

```bash
node --check frontend/assets/js/app.js
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
python backend/manage.py test apps.accounts apps.students apps.teachers apps.academics apps.attendance apps.fees apps.examinations apps.dashboard
```

Configure a reachable PostgreSQL database in `.env` before running these commands. A GitHub Actions workflow also runs the checks and tests against PostgreSQL on pushes and pull requests.

## Deployment (Render)

A Render Blueprint is provided in `render.yaml`. It describes:
- A Django API web service (`academiccore-systems-api`) using Gunicorn and WhiteNoise.
- A static frontend site (`academiccore-systems-frontend`).
- A managed PostgreSQL database (`academiccore-db`).
- Production environment variables, CORS/CSRF origins, HTTPS redirect and a health-check endpoint.

Deployment steps:
1. Push the branch/PR changes to GitHub and create or review the Render Blueprint from `render.yaml`.
2. Confirm the generated PostgreSQL database and both services. Render provisions the `DATABASE_URL`; never paste credentials into source code.
3. Wait for the API health check at `https://academiccore-systems-api.onrender.com/api/health/`.
4. Open the Django service Shell and create the first administrator with `python manage.py createsuperuser`.
5. Sign in through the static frontend at `https://academiccore-systems-frontend.onrender.com`.
6. Add academic years, classes, sections, subjects, user accounts, students and enrollments in Django Admin before testing attendance, fees and examinations.
7. Verify login, role permissions, student CRUD, attendance, invoice/payment flows, exam marks and reports using real test accounts.

The frontend defaults to the local Django URL on `localhost`/ `127.0.0.1` and the Render API URL on deployed hosts. To use another API host, set `window.ACADEMICCORE_API_URL` before `app.js` loads.

The blueprint is deployment configuration, not proof of a live deployment. Production service creation requires the repository owner's Render account and confirmation of the database plan. Render's Free PostgreSQL databases currently expire 30 days after creation, and Free web services spin down after 15 minutes of inactivity. Render explicitly advises against using free instances for production applications. Use a paid database/service plan, backups and a tested recovery process for real school data.

## Current implementation status

- [x] Frontend/backend project structure
- [x] Custom email-based user model and initial migration
- [x] JWT authentication and authenticated profile endpoint
- [x] Reusable role-based permission classes
- [x] Student and Teacher models, migrations, Django Admin and CRUD APIs
- [x] Student Management frontend integration with live API CRUD, search, filters and exports
- [x] Object-level access restrictions and API tests
- [x] PostgreSQL-backed GitHub Actions test workflow
- [x] Academic year, class, section and subject models and CRUD APIs
- [x] Attendance model, migration, admin, CRUD API and access-control tests
- [x] Fee management models, migrations, payment APIs, reports and access-control tests
- [x] Student enrollment by academic year and section, with capacity and roll-number validation
- [x] Examination schedules, subject schedules, marks entry, grade calculation, result reports and access-control tests
- [x] Role-aware dashboard summary API with live school, attendance, finance and academic metrics
- [ ] Local PostgreSQL runtime verification
- [x] Teacher Management frontend integration with live CRUD, search, status filter and exports
- [x] Attendance frontend integration with section enrollments, daily status saving and reports
- [x] Fee Management frontend integration with fee structures, invoices, payments and due reports
- [x] Examination frontend integration with exam schedules, subject schedules, marks entry, calculated grades and reports
- [x] Render deployment blueprint for frontend, Django API and managed PostgreSQL
- [x] Settings profile, password-change and notification-preference API integration
- [ ] Final live deployment and post-deployment smoke test

## Security

Never commit `.env`, database credentials, secret keys, or production data. Use `.env.example` only for placeholder configuration. `DJANGO_SECRET_KEY` is required at startup; the application intentionally refuses to start if it is missing. Keep the local `.env` file private and use a separately generated production secret in Render.
