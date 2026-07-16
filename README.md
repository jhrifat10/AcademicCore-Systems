# EduCore Lite — School Management System (Simple Version)

A modern, responsive School Management dashboard built with **only frontend technologies** — no backend, no build tools, no frameworks. Just open `index.html` or use VS Code Live Server.

## 📁 Folder structure (exactly as required — no extra files)

```
school-management/
├── index.html          → redirects to login.html
├── login.html
├── dashboard.html
├── students.html        → full CRUD reference module
├── teachers.html         → same CRUD pattern as students
├── attendance.html
├── settings.html
├── assets/
│   ├── css/
│   │   └── style.css    → ALL styles for every page (single file)
│   ├── js/
│   │   └── app.js         → ALL JavaScript for every page (single file)
│   └── images/
└── README.md
```

Only **one CSS file** and **one JS file** — every page loads the same two files, and each function in `app.js` checks whether its target element exists before running, so nothing breaks across pages.

## 🚀 How to run

**Option A — Just open it:**
Double-click `index.html` (or `login.html`) — it opens in your browser.

**Option B — VS Code Live Server (recommended):**
1. Install the "Live Server" extension in VS Code.
2. Open this `school-management` folder in VS Code (`File → Open Folder`) — make sure this is the folder you open, not a parent folder containing it.
3. Right-click `login.html` → **Open with Live Server**.

## 🧱 Tech stack (CDN only, no npm install needed)

- HTML5, CSS3, JavaScript (ES6)
- Bootstrap 5 — layout & components
- Font Awesome — icons
- AOS — scroll animations
- Chart.js — dashboard charts
- DataTables.js — sortable/searchable/paginated tables
- SweetAlert2 — toast notifications & confirmation dialogs
- FullCalendar.js — dashboard calendar

## ✅ What's built

| Page | What it does |
|---|---|
| **Login** | Email/password form with validation + show/hide password |
| **Dashboard** | Stat widgets, income/expense chart, attendance donut, student performance line chart, mini calendar, activity feed, notifications |
| **Students** | Full CRUD: add/edit modal, delete with confirmation, search, class/status filters, pagination, Excel export, PDF export, print |
| **Teachers** | Same CRUD pattern as Students (add/edit/delete/search/pagination) |
| **Attendance** | Mark Present/Late/Absent per student, save button |
| **Settings** | Tabbed profile / security / notification preferences forms |

## 🎨 Design

- **Colors**: navy/indigo primary, teal accent, amber for warnings, coral for destructive actions — defined as CSS variables at the top of `style.css`
- **Glassmorphism** cards (frosted blur) throughout
- **Dark/Light mode** toggle in the top navbar, saved in `localStorage`
- Fully responsive: sidebar collapses into a mobile drawer below 992px width

## 🧩 Adding a new module (e.g. "Parents")

1. Copy `teachers.html` → `parents.html`, rename labels/fields.
2. In `app.js`, copy the "TEACHERS CRUD" section, rename the data array and function names (e.g. `parentsData`, `initParentsPage()`), and call `initParentsPage()` in the `DOMContentLoaded` listener at the bottom of the file.
3. Add `{ href: 'parents.html', icon: 'fa-people-roof', label: 'Parents' }` to the `NAV_ITEMS` array so it appears in the sidebar automatically on every page.

No other files need to change — this is why everything lives in one `style.css` and one `app.js`.
