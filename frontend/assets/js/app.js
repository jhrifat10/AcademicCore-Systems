/**
 * =========================================================================
 * AcademicCore Systems — School Management System
 * app.js — ALL JavaScript for the entire project lives in this ONE file
 * (per project rule: no extra JS files).
 *
 * Every function below checks that its target element exists before
 * running, so this single file can be safely included on every page —
 * only the code relevant to the current page actually executes.
 *
 * Sections:
 *   1. Theme (dark/light) toggle — persisted in localStorage
 *   2. Sidebar navigation config + injection (single source of truth)
 *   3. Topbar injection
 *   4. Sidebar/topbar interaction (collapse, mobile drawer, theme switch)
 *   5. Page loader
 *   6. Toast + Confirm dialog helpers (SweetAlert2 wrappers)
 *   7. Login form validation
 *   8. Dashboard: animated counters, Chart.js charts, FullCalendar
 *   9. Students CRUD (DataTables)
 *   10. Teachers CRUD (DataTables)
 *   11. Attendance marking page
 *   12. Settings page (tabs + profile form)
 * =========================================================================
 */

/* ------------------------------------------------------------------- *
 * 1. THEME TOGGLE
 * ------------------------------------------------------------------- */
(function initTheme() {
  const saved = localStorage.getItem('sms_theme') || 'light';
  document.documentElement.setAttribute('data-theme', saved);
})();

function toggleTheme(isDark) {
  const value = isDark ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', value);
  localStorage.setItem('sms_theme', value);
}

/* ------------------------------------------------------------------- *
 * 2. SIDEBAR NAV CONFIG
 *    Single array drives the sidebar on every internal page — add a
 *    page here once and it shows up everywhere with active-state
 *    highlighting handled automatically.
 * ------------------------------------------------------------------- */
const NAV_ITEMS = [
  { href: 'dashboard.html', icon: 'fa-grid-2', label: 'Dashboard' },
  { href: 'students.html', icon: 'fa-user-graduate', label: 'Students' },
  { href: 'teachers.html', icon: 'fa-chalkboard-user', label: 'Teachers' },
  { href: 'attendance.html', icon: 'fa-clipboard-check', label: 'Attendance' },
  { href: 'fees.html', icon: 'fa-wallet', label: 'Fees' },
  { href: 'examinations.html', icon: 'fa-file-pen', label: 'Examinations' },
  { href: 'settings.html', icon: 'fa-gear', label: 'Settings' },
];

function currentPageName() {
  const path = window.location.pathname.split('/').pop();
  return path === '' ? 'dashboard.html' : path;
}

function buildSidebar() {
  const mount = document.getElementById('sidebarMount');
  if (!mount) return;
  const active = currentPageName();

  const links = NAV_ITEMS.map((item) => `
    <a href="${item.href}" class="nav-link${item.href === active ? ' active' : ''}">
      <i class="fa-solid ${item.icon}"></i>
      <span>${item.label}</span>
    </a>`).join('');

  mount.innerHTML = `
    <aside class="app-sidebar">
      <div class="side-brand">
        <div class="brand-icon"><i class="fa-solid fa-graduation-cap text-white"></i></div>
        <div>
          <div class="brand-text">AcademicCore Systems</div>
          <div class="brand-sub">School Management</div>
        </div>
      </div>
      <nav class="side-nav">${links}</nav>
      <div class="p-3 border-top" style="border-color:rgba(255,255,255,0.08) !important;">
        <a href="login.html" class="nav-link" data-logout>
          <i class="fa-solid fa-right-from-bracket"></i>
          <span>Log Out</span>
        </a>
      </div>
    </aside>
    <div class="sidebar-overlay" id="sidebarOverlay"></div>`;
}

/* ------------------------------------------------------------------- *
 * 3. TOPBAR
 * ------------------------------------------------------------------- */
function buildTopbar() {
  const mount = document.getElementById('topbarMount');
  if (!mount) return;

  mount.innerHTML = `
    <header class="app-topbar">
      <button class="topbar-btn d-lg-none" id="openSidebarBtn" aria-label="Open menu">
        <i class="fa-solid fa-bars"></i>
      </button>
      <div class="search-box d-none d-md-block">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input type="search" class="form-control" placeholder="Search…">
      </div>
      <div class="ms-auto d-flex align-items-center gap-2">
        <label class="theme-switch" title="Toggle dark mode">
          <input type="checkbox" id="themeCheckbox" class="d-none">
          <span class="knob"><i class="fa-solid fa-sun"></i></span>
        </label>
        <button class="topbar-btn" title="Notifications"><i class="fa-regular fa-bell"></i><span class="dot"></span></button>
        <div class="dropdown">
          <div class="user-box" data-bs-toggle="dropdown">
            <img src="https://i.pravatar.cc/72?img=47" alt="Admin">
            <div class="d-none d-md-block">
              <div class="u-name" id="topbarUserName">User</div>
              <div class="u-role" id="topbarUserRole">Account</div>
            </div>
          </div>
          <ul class="dropdown-menu dropdown-menu-end shadow border-0 mt-2">
            <li><a class="dropdown-item" href="settings.html"><i class="fa-solid fa-user me-2"></i>My Profile</a></li>
            <li><a class="dropdown-item" href="settings.html"><i class="fa-solid fa-gear me-2"></i>Settings</a></li>
            <li><hr class="dropdown-divider"></li>
            <li><a class="dropdown-item text-danger" href="login.html" data-logout><i class="fa-solid fa-right-from-bracket me-2"></i>Log Out</a></li>
          </ul>
        </div>
      </div>
    </header>`;
}

/* ------------------------------------------------------------------- *
 * 4. SHELL INTERACTIONS (mobile drawer + theme checkbox)
 * ------------------------------------------------------------------- */
function initShellInteractions() {
  const shell = document.querySelector('.app-shell');
  if (!shell) return;

  const openBtn = document.getElementById('openSidebarBtn');
  const overlay = document.getElementById('sidebarOverlay');
  const themeCheckbox = document.getElementById('themeCheckbox');

  themeCheckbox.checked = document.documentElement.getAttribute('data-theme') === 'dark';

  openBtn?.addEventListener('click', () => shell.classList.add('sidebar-open'));
  overlay?.addEventListener('click', () => shell.classList.remove('sidebar-open'));
  document.querySelectorAll('.side-nav .nav-link').forEach((l) =>
    l.addEventListener('click', () => shell.classList.remove('sidebar-open'))
  );
  themeCheckbox?.addEventListener('change', (e) => toggleTheme(e.target.checked));
}

/* ------------------------------------------------------------------- *
 * 5. PAGE LOADER
 * ------------------------------------------------------------------- */
function initPageLoader() {
  const loader = document.getElementById('pageLoader');
  if (!loader) return;
  window.addEventListener('load', () => setTimeout(() => loader.classList.add('hide'), 300));
}

/* ------------------------------------------------------------------- *
 * 6. TOAST + CONFIRM HELPERS (SweetAlert2)
 * ------------------------------------------------------------------- */
function showToast(icon, title) {
  if (typeof Swal === 'undefined') { alert(title); return; }
  Swal.mixin({
    toast: true,
    position: 'top-end',
    showConfirmButton: false,
    timer: 3000,
    timerProgressBar: true,
  }).fire({ icon, title });
}

async function confirmDelete(name = 'this record') {
  if (typeof Swal === 'undefined') return confirm(`Delete ${name}?`);
  const result = await Swal.fire({
    title: 'Delete record?',
    text: `This will permanently remove ${name}. This cannot be undone.`,
    icon: 'warning',
    showCancelButton: true,
    confirmButtonText: 'Delete',
    cancelButtonText: 'Cancel',
    confirmButtonColor: '#ef5d60',
    reverseButtons: true,
  });
  return result.isConfirmed;
}

/* ------------------------------------------------------------------- *
 * 7. LOGIN FORM VALIDATION
 * ------------------------------------------------------------------- */
const defaultApiBase = ['localhost', '127.0.0.1'].includes(window.location.hostname) ? 'http://127.0.0.1:8000' : 'https://academiccore-systems-api.onrender.com';
const ACADEMICCORE_API_BASE = (window.ACADEMICCORE_API_URL || defaultApiBase).replace(/\/+$/, '');
function getStoredToken(key) { return sessionStorage.getItem(key) || localStorage.getItem(key); }
function clearAuthTokens() {
  ['academiccore_access','academiccore_refresh'].forEach((key) => {
    sessionStorage.removeItem(key); localStorage.removeItem(key);
  });
}
function storeAuthTokens(data, remember) {
  clearAuthTokens();
  const storage = remember ? localStorage : sessionStorage;
  storage.setItem('academiccore_access', data.access);
  if (data.refresh) storage.setItem('academiccore_refresh', data.refresh);
}
function logout() { clearAuthTokens(); window.location.href = 'login.html'; }
async function apiRequest(path, options = {}, allowRefresh = true) {
  const headers = new Headers(options.headers || {});
  headers.set('Accept','application/json');
  if (options.body && !headers.has('Content-Type')) headers.set('Content-Type','application/json');
  const access = getStoredToken('academiccore_access');
  if (access) headers.set('Authorization','Bearer ' + access);
  let response;
  try { response = await fetch(ACADEMICCORE_API_BASE + path,{...options,headers}); }
  catch (error) { throw new Error('Cannot connect to the API. Start Django and check CORS settings.'); }
  if (response.status === 401 && allowRefresh) {
    const refresh = getStoredToken('academiccore_refresh');
    if (refresh) {
      const refreshed = await fetch(ACADEMICCORE_API_BASE + '/api/auth/token/refresh/',{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({refresh}),
      }).catch(() => null);
      if (refreshed && refreshed.ok) {
        const tokens = await refreshed.json();
        storeAuthTokens({access:tokens.access,refresh:tokens.refresh || refresh},!!localStorage.getItem('academiccore_refresh'));
        return apiRequest(path,options,false);
      }
    }
    logout();
    throw new Error('Session expired. Please sign in again.');
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    const messages = Object.entries(payload).flatMap(([key, value]) => {
      const parts = Array.isArray(value) ? value : [value];
      return parts.map((part) => (key === 'detail' || key === 'non_field_errors') ? String(part) : key.replaceAll('_', ' ') + ': ' + String(part));
    });
    throw new Error(messages.join(' ') || 'Request failed (' + response.status + ').');
  }
  return response.status === 204 ? null : response.json();
}
async function apiRequestAll(path) {
  const rows = [];
  const initialUrl = new URL(path, ACADEMICCORE_API_BASE);
  if (!initialUrl.searchParams.has('page') && !initialUrl.searchParams.has('page_size')) {
    initialUrl.searchParams.set('page', '1');
  }
  let nextPath = initialUrl.pathname + initialUrl.search;
  while (nextPath) {
    const page = await apiRequest(nextPath);
    if (Array.isArray(page)) {
      rows.push(...page);
      break;
    }
    rows.push(...(page.results || []));
    if (!page.next) break;
    const nextUrl = new URL(page.next, ACADEMICCORE_API_BASE);
    nextPath = nextUrl.pathname + nextUrl.search;
  }
  return rows;
}

function initLoginForm() {
  const form = document.getElementById('loginForm');
  if (!form) return;
  document.querySelectorAll('.pw-toggle').forEach((icon) => icon.addEventListener('click', () => {
    const input = document.querySelector(icon.dataset.target);
    input.type = input.type === 'password' ? 'text' : 'password';
    icon.classList.toggle('fa-eye'); icon.classList.toggle('fa-eye-slash');
  }));
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const email = document.getElementById('loginEmail');
    const password = document.getElementById('loginPassword');
    const remember = document.getElementById('rememberMe').checked;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.value.trim()) || !password.value) {
      showToast('error','Enter a valid email address and password.'); return;
    }
    const button = form.querySelector('button[type="submit"]');
    const original = button.innerHTML;
    button.disabled = true;
    button.innerHTML = '<span class="btn-mini-spinner"></span> Signing in…';
    try {
      const response = await fetch(ACADEMICCORE_API_BASE + '/api/auth/token/',{
        method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},
        body:JSON.stringify({email:email.value.trim(),password:password.value}),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload.detail || 'Incorrect email or password.');
      storeAuthTokens(payload,remember);
      window.location.href = 'dashboard.html';
    } catch (error) {
      showToast('error',error.message || 'Unable to sign in.');
    } finally { button.disabled = false; button.innerHTML = original; }
  });
}


function initPasswordResetForms() {
  const requestForm = document.getElementById('passwordResetRequestForm');
  requestForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = requestForm.querySelector('button[type="submit"]');
    const email = document.getElementById('resetEmail').value.trim();
    button.disabled = true;
    try {
      const response = await fetch(ACADEMICCORE_API_BASE + '/api/auth/password/reset/request/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', Accept: 'application/json'},
        body: JSON.stringify({email}),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload.detail || payload.email?.[0] || 'Unable to request a reset link.');
      requestForm.reset();
      showToast('success', payload.detail || 'If the account exists, reset instructions have been sent.');
    } catch (error) {
      showToast('error', error.message || 'Unable to request a reset link.');
    } finally {
      button.disabled = false;
    }
  });

  const confirmForm = document.getElementById('passwordResetConfirmForm');
  confirmForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = confirmForm.querySelector('button[type="submit"]');
    const params = new URLSearchParams(window.location.search);
    const uid = params.get('uid');
    const token = params.get('token');
    const password = document.getElementById('resetNewPassword').value;
    const confirmation = document.getElementById('resetConfirmPassword').value;
    if (!uid || !token) {
      showToast('error', 'The password reset link is incomplete. Request a new link.');
      return;
    }
    if (password !== confirmation) {
      showToast('error', 'The passwords do not match.');
      return;
    }
    button.disabled = true;
    try {
      const response = await fetch(ACADEMICCORE_API_BASE + '/api/auth/password/reset/confirm/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', Accept: 'application/json'},
        body: JSON.stringify({uid, token, new_password: password, confirm_password: confirmation}),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        const details = Object.values(payload).flatMap(value => Array.isArray(value) ? value : [value]);
        throw new Error(details.join(' ') || 'This reset link is invalid or expired.');
      }
      confirmForm.reset();
      await Swal.fire({icon: 'success', title: 'Password updated', text: payload.detail || 'You can now sign in.', confirmButtonText: 'Go to sign in'});
      window.location.href = 'login.html';
    } catch (error) {
      showToast('error', error.message || 'Unable to reset password.');
    } finally {
      button.disabled = false;
    }
  });
}

function dashboardEscape(value) {
  return String(value == null ? '' : value).replace(/[&<>"']/g,function(char) {
    const map={'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'};
    return map[char];
  });
}
function dashboardMoney(value) {
  return new Intl.NumberFormat('en-BD',{style:'currency',currency:'BDT',maximumFractionDigits:2}).format(Number(value || 0));
}
function dashboardMetric(icon,style,label,value) {
  return '<div class="col-6 col-xl-3"><div class="glass-card hover-lift stat-card h-100">' +
    '<div class="stat-icon '+style+'"><i class="fa-solid '+icon+'"></i></div><div><div class="stat-value">' +
    dashboardEscape(value == null ? 0 : value)+'</div><div class="stat-label">'+dashboardEscape(label)+'</div></div></div></div>';
}
function dashboardFinance(finance) {
  finance=finance || {};
  return '<div class="d-flex justify-content-between py-2 border-bottom"><span class="text-soft">Collected this month</span><strong>'+
    dashboardMoney(finance.collected_this_month)+'</strong></div><div class="d-flex justify-content-between py-2 border-bottom">'+
    '<span class="text-soft">Outstanding balance</span><strong>'+dashboardMoney(finance.outstanding_balance)+
    '</strong></div><div class="d-flex justify-content-between py-2"><span class="text-soft">Unpaid invoices</span><strong>'+
    Number(finance.unpaid_invoice_count || 0).toLocaleString()+'</strong></div>';
}
function dashboardAttendance(target,attendance) {
  attendance=attendance || {};
  const rate=Number(attendance.attendance_rate || 0);
  target.innerHTML='<div class="d-flex justify-content-between mb-2"><span>Attendance rate</span><strong>'+rate.toFixed(1)+
    '%</strong></div><div class="progress mb-3" style="height:10px"><div class="progress-bar" style="width:'+
    Math.min(100,Math.max(0,rate))+'%;background:var(--teal)"></div></div><div class="row g-2 text-center">'+
    [['present','Present'],['absent','Absent'],['late','Late'],['excused','Excused']].map(function(item) {
      return '<div class="col-3"><div class="fw-bold">'+Number(attendance[item[0]] || 0)+
        '</div><div class="small text-mute">'+item[1]+'</div></div>';
    }).join('')+'</div><div class="small text-mute mt-3">Based on '+Number(attendance.total || 0)+' attendance record(s).</div>';
}
function dashboardExams(target,exams) {
  if(!exams || !exams.length) { target.innerHTML='<div class="text-soft small">No upcoming scheduled exams.</div>'; return; }
  target.innerHTML=exams.map(function(exam) {
    return '<div class="activity-row"><div class="activity-icon icon-2"><i class="fa-solid fa-book-open"></i></div><div>'+
      '<div class="fw-semibold">'+dashboardEscape(exam.name)+'</div><div class="small text-mute">'+
      dashboardEscape(exam.school_class)+' · '+dashboardEscape(exam.exam_type)+'</div><div class="small text-mute">'+
      dashboardEscape(exam.start_date)+' – '+dashboardEscape(exam.end_date)+'</div></div></div>';
  }).join('');
}
function renderDashboard(data,user) {
  const role=data.role;
  const overview=data.overview || {};
  const attendance=data.attendance_today || data.attendance_this_month || {};
  document.getElementById('dashboardWelcome').textContent='Welcome back, '+(user.full_name || user.first_name || 'there')+' 👋';
  document.getElementById('dashboardSubtitle').textContent='Your latest information from AcademicCore Systems.';
  document.getElementById('topbarUserName').textContent=user.full_name || user.email || 'User';
  document.getElementById('topbarUserRole').textContent=(user.role || role).replace(/_/g,' ');
  const metrics=document.getElementById('dashboardMetrics');
  const attendanceColumn=document.getElementById('dashboardAttendanceColumn');
  const financeColumn=document.getElementById('dashboardFinanceColumn');
  if(role==='admin') {
    metrics.innerHTML=[
      dashboardMetric('fa-user-graduate','icon-1','Active Students',overview.total_students),
      dashboardMetric('fa-chalkboard-user','icon-2','Active Teachers',overview.total_teachers),
      dashboardMetric('fa-school','icon-3','Active Classes',overview.total_classes),
      dashboardMetric('fa-layer-group','icon-4','Active Sections',overview.total_sections)
    ].join('');
    document.getElementById('dashboardFinance').innerHTML=dashboardFinance(data.finance);
  } else if(role==='accountant') {
    metrics.innerHTML=[
      dashboardMetric('fa-user-graduate','icon-1','Active Students',overview.active_students),
      dashboardMetric('fa-file-invoice-dollar','icon-2','Active Fee Structures',overview.active_fee_structures),
      dashboardMetric('fa-money-bill-transfer','icon-3','Payments This Month',data.finance.payments_this_month),
      dashboardMetric('fa-receipt','icon-4','Unpaid Invoices',data.finance.unpaid_invoice_count)
    ].join('');
    attendanceColumn.classList.add('d-none');
    document.getElementById('dashboardFinance').innerHTML=dashboardFinance(data.finance);
  } else if(role==='teacher') {
    metrics.innerHTML=[
      dashboardMetric('fa-people-group','icon-1','Assigned Sections',overview.assigned_sections),
      dashboardMetric('fa-user-graduate','icon-2','Enrolled Students',overview.enrolled_students),
      dashboardMetric('fa-book','icon-3','Assigned Subjects',overview.assigned_subjects),
      dashboardMetric('fa-calendar-check','icon-4','Attendance Today',attendance.total)
    ].join('');
    financeColumn.classList.add('d-none');
  } else if(role==='student') {
    const profile=data.profile || {};
    metrics.innerHTML=[
      dashboardMetric('fa-id-card','icon-1','Admission Number',profile.admission_number || 'Not linked'),
      dashboardMetric('fa-school','icon-2','Class / Section',profile.class ? profile.class+' / '+profile.section : 'Not assigned'),
      dashboardMetric('fa-list-ol','icon-3','Roll Number',profile.roll_number == null ? '—' : profile.roll_number),
      dashboardMetric('fa-wallet','icon-4','Outstanding Fee',dashboardMoney(data.fees.outstanding_balance))
    ].join('');
    document.getElementById('attendancePeriod').textContent='This month';
    financeColumn.classList.add('d-none');
    attendanceColumn.querySelector('.card-head h6').textContent='My Attendance';
    document.getElementById('dashboardProfileColumn').classList.remove('d-none');
    document.getElementById('dashboardResultsColumn').classList.remove('d-none');
    document.getElementById('dashboardProfile').innerHTML=
      '<div class="d-flex justify-content-between py-2 border-bottom"><span>Academic Year</span><strong>'+
      dashboardEscape(profile.academic_year || '—')+'</strong></div><div class="d-flex justify-content-between py-2 border-bottom">'+
      '<span>Admission Status</span><strong>'+dashboardEscape(profile.status || '—')+'</strong></div>';
    const results=data.recent_results || [];
    document.getElementById('dashboardResults').innerHTML=results.length ? results.map(function(result) {
      return '<div class="activity-row"><div class="activity-icon icon-3"><i class="fa-solid fa-award"></i></div><div><div class="fw-semibold">'+
        dashboardEscape(result.exam)+' · '+dashboardEscape(result.subject)+'</div><div class="small text-mute">'+
        dashboardEscape(result.marks_obtained)+' / '+dashboardEscape(result.max_marks)+' marks · Grade '+
        dashboardEscape(result.grade)+' · GPA '+dashboardEscape(result.grade_point)+'</div></div></div>';
    }).join('') : '<div class="text-soft small">No published results yet.</div>';
  }
  if(role!=='accountant') dashboardAttendance(document.getElementById('dashboardAttendance'),attendance);
  dashboardExams(document.getElementById('dashboardExams'),data.upcoming_exams || []);
}
async function initDashboardPage() {
  if(!document.getElementById('dashboardMetrics')) return;
  if(!getStoredToken('academiccore_access')) { window.location.href='login.html'; return; }
  const loading=document.getElementById('dashboardLoading');
  const error=document.getElementById('dashboardError');
  try {
    const response=await Promise.all([apiRequest('/api/dashboard/summary/'),apiRequest('/api/auth/me/')]);
    renderDashboard(response[0],response[1]);
  } catch(err) {
    error.textContent=err.message;
    error.classList.remove('d-none');
  } finally { loading.classList.add('d-none'); }
}

/* ------------------------------------------------------------------- *
 * 8. DASHBOARD: counters, charts, calendar
 * ------------------------------------------------------------------- */
function animateStatCounters() {
  document.querySelectorAll('.stat-value[data-count]').forEach((el) => {
    const target = parseInt(el.dataset.count, 10) || 0;
    const start = performance.now();
    const duration = 1000;
    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      el.textContent = Math.floor(eased * target).toLocaleString();
      if (progress < 1) requestAnimationFrame(tick);
      else el.textContent = target.toLocaleString();
    }
    requestAnimationFrame(tick);
  });
}

function buildIncomeExpenseChart() {
  const ctx = document.getElementById('financeChart');
  if (!ctx || typeof Chart === 'undefined') return;
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'],
      datasets: [
        { label: 'Income', data: [142000, 151000, 149500, 167000, 172400, 186420], backgroundColor: 'rgba(14,165,164,0.75)', borderRadius: 8, maxBarThickness: 26 },
        { label: 'Expenses', data: [88000, 91200, 87500, 90100, 92300, 94110], backgroundColor: 'rgba(61,82,179,0.55)', borderRadius: 8, maxBarThickness: 26 },
      ],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: 'top', align: 'end' } },
      scales: { y: { ticks: { callback: (v) => '$' + v / 1000 + 'k' } } },
    },
  });
}

function buildPerformanceChart() {
  const ctx = document.getElementById('performanceChart');
  if (!ctx || typeof Chart === 'undefined') return;
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Term 1', 'Term 2', 'Term 3', 'Term 4', 'Term 5'],
      datasets: [{
        label: 'Average Score',
        data: [68, 71, 75, 74, 80],
        borderColor: '#0ea5a4',
        backgroundColor: 'rgba(14,165,164,0.15)',
        tension: 0.4,
        fill: true,
        pointBackgroundColor: '#0ea5a4',
      }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { y: { min: 50, max: 100 } },
    },
  });
}

function buildAttendanceDonut() {
  const ctx = document.getElementById('attendanceDonut');
  if (!ctx || typeof Chart === 'undefined') return;
  new Chart(ctx, {
    type: 'doughnut',
    data: { labels: ['Present', 'Late', 'Absent'], datasets: [{ data: [92, 5, 3], backgroundColor: ['#0ea5a4', '#f5a623', '#ef5d60'], borderWidth: 0 }] },
    options: { responsive: true, maintainAspectRatio: false, cutout: '72%', plugins: { legend: { display: false } } },
  });
}

function buildMiniCalendar() {
  const el = document.getElementById('miniCalendar');
  if (!el || typeof FullCalendar === 'undefined') return;
  new FullCalendar.Calendar(el, {
    initialView: 'dayGridMonth',
    headerToolbar: { left: 'prev,next', center: 'title', right: '' },
    height: 360,
    events: [
      { title: 'Mid-Term Exams', start: '2026-07-22', color: '#f5a623' },
      { title: 'Parent Meet', start: '2026-07-18', color: '#3d52b3' },
      { title: 'Sports Day', start: '2026-08-03', color: '#0ea5a4' },
    ],
  }).render();
}

/* ------------------------------------------------------------------- *
 * 9. STUDENTS CRUD — Django REST API
 * ------------------------------------------------------------------- */
let studentsData = [];
let studentsTable;
function studentEscape(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}
function studentStatusLabel(status) { return ({active:'Active',inactive:'Inactive',graduated:'Graduated',transferred:'Transferred'})[status] || status; }
function studentStatusBadge(status) {
  const classes={active:'badge-active',inactive:'badge-inactive',graduated:'badge-leave',transferred:'badge-leave'};
  return `<span class="badge-status ${classes[status]||'badge-inactive'}">${studentEscape(studentStatusLabel(status))}</span>`;
}
function studentDisplayName(s){return s.full_name||s.student_name||s.user_email||'Name not provided';}
function studentDate(value){return value?String(value).slice(0,10):'';}
function initStudentsPage(){
  const tableEl=document.getElementById('studentsTable');
  if(!tableEl||typeof $==='undefined')return;
  const canManage=(role)=>['admin','super_admin'].includes(role);
  const rowArray=(s,editable)=>[
    `<div class="d-flex align-items-center gap-2"><div class="brand-icon" style="width:36px;height:36px;min-width:36px"><i class="fa-solid fa-user-graduate text-white"></i></div><div><div class="fw-semibold">${studentEscape(studentDisplayName(s))}</div><div class="small text-mute">${studentEscape(s.user_email||'No linked login account')}</div></div></div>`,
    studentEscape(s.admission_number),studentEscape(s.guardian_name||'—'),studentEscape(s.guardian_phone||'—'),studentStatusBadge(s.status),
    editable?`<div class="d-flex justify-content-end gap-1 no-print"><button class="btn btn-icon btn-outline-brand btn-sm btn-edit-student" data-id="${s.id}" aria-label="Edit student"><i class="fa-solid fa-pen"></i></button><button class="btn btn-icon btn-outline-brand btn-sm text-danger btn-delete-student" data-id="${s.id}" aria-label="Delete student"><i class="fa-solid fa-trash"></i></button></div>`:'<span class="small text-mute">View only</span>'
  ];
  function resetStudentForm(){document.getElementById('studentModalLabel').textContent='Add Student';document.getElementById('studentForm').reset();document.getElementById('studentIdField').value='';}
  function openEditStudentModal(id){
    const s=studentsData.find(x=>x.id===id);if(!s)return;
    document.getElementById('studentModalLabel').textContent='Edit Student';document.getElementById('studentIdField').value=s.id;
    document.getElementById('stuNameField').value=studentDisplayName(s)==='Name not provided'?'':studentDisplayName(s);
    document.getElementById('stuRollField').value=s.admission_number||'';
    document.getElementById('stuDobField').value=studentDate(s.date_of_birth);
    document.getElementById('stuGenderField').value=s.gender||'';
    document.getElementById('stuGuardianField').value=s.guardian_name||'';
    document.getElementById('stuContactField').value=s.guardian_phone||'';
    document.getElementById('stuAddressField').value=s.address||'';
    document.getElementById('stuAdmissionDateField').value=studentDate(s.admission_date);
    document.getElementById('stuStatusField').value=s.status||'active';
    bootstrap.Modal.getOrCreateInstance(document.getElementById('studentModal')).show();
  }
  function getStudentPayload(){return {
    student_name:document.getElementById('stuNameField').value.trim(),
    admission_number:document.getElementById('stuRollField').value.trim(),
    date_of_birth:document.getElementById('stuDobField').value||null,
    gender:document.getElementById('stuGenderField').value,
    guardian_name:document.getElementById('stuGuardianField').value.trim(),
    guardian_phone:document.getElementById('stuContactField').value.trim(),
    address:document.getElementById('stuAddressField').value.trim(),
    admission_date:document.getElementById('stuAdmissionDateField').value||undefined,
    status:document.getElementById('stuStatusField').value
  };}
  function showStudentError(error){showToast('error',error.message||'Unable to complete the student request.');}
  async function reloadStudentRows(){const data=await apiRequestAll('/api/students/');studentsData=Array.isArray(data)?data:(data.results||[]);studentsTable.clear().rows.add(studentsData).draw();}
  async function loadStudents(){
    const tbody=tableEl.querySelector('tbody');tbody.innerHTML='<tr><td colspan="6" class="text-center text-muted py-4">Loading students…</td></tr>';
    try{
      const [data,profile]=await Promise.all([apiRequestAll('/api/students/'),apiRequest('/api/auth/me/')]);
      studentsData=Array.isArray(data)?data:(data.results||[]);const editable=canManage(profile.role);
      document.getElementById('addStudentBtn')?.classList.toggle('d-none',!editable);
      document.getElementById('saveStudentBtn')?.classList.toggle('d-none',!editable);
      studentsTable=$(tableEl).DataTable({data:studentsData,columns:[{data:null},{data:null},{data:null},{data:null},{data:null},{data:null,orderable:false}],
        columnDefs:[{targets:'_all',render:(v,t,row,meta)=>meta.col===4&&t!=='display'?row.status:rowArray(row,editable)[meta.col]}],pageLength:10,lengthMenu:[10,25,50],order:[[1,'asc']],
        language:{emptyTable:'No student records found.',search:'',searchPlaceholder:'Search students…'},
        dom:`<'d-flex flex-wrap justify-content-between align-items-center mb-3'f>rt<'d-flex flex-wrap justify-content-between align-items-center mt-3'ip>`});
      if(!editable)studentsTable.columns(5).visible(false);
      document.getElementById('filterStatusSelect')?.addEventListener('change',()=>{const v=document.getElementById('filterStatusSelect').value;studentsTable.column(4).search(v?'^'+v+'$':'',true,false).draw();});
    }catch(error){tbody.innerHTML=`<tr><td colspan="6" class="text-center text-danger py-4">${studentEscape(error.message)}</td></tr>`;showStudentError(error);}
  }
  async function saveStudent(){
    const payload=getStudentPayload();if(!payload.student_name||!payload.admission_number){showToast('error','Student name and admission number are required.');return;}
    const id=document.getElementById('studentIdField').value;const button=document.getElementById('saveStudentBtn');button.disabled=true;
    try{await apiRequest(id?`/api/students/${id}/`:'/api/students/',{method:id?'PATCH':'POST',body:JSON.stringify(payload)});
      await reloadStudentRows();bootstrap.Modal.getOrCreateInstance(document.getElementById('studentModal')).hide();showToast('success',id?'Student updated successfully.':'Student added successfully.');
    }catch(error){showStudentError(error);}finally{button.disabled=false;}
  }
  async function deleteStudent(id){const s=studentsData.find(x=>x.id===id);if(!s||!(await confirmDelete(`"${studentDisplayName(s)}"`)))return;
    try{await apiRequest(`/api/students/${id}/`,{method:'DELETE'});await reloadStudentRows();showToast('success','Student deleted successfully.');}catch(error){showStudentError(error);}}
  document.getElementById('addStudentBtn')?.addEventListener('click',resetStudentForm);
  document.getElementById('saveStudentBtn')?.addEventListener('click',saveStudent);
  document.getElementById('printStudentsBtn')?.addEventListener('click',()=>window.print());
  const exportRows=()=>studentsData.map(s=>({name:studentDisplayName(s),admission_number:s.admission_number,guardian:s.guardian_name,contact:s.guardian_phone,status:studentStatusLabel(s.status)}));
  document.getElementById('exportExcelBtn')?.addEventListener('click',()=>exportTableToExcel(exportRows(),['name','admission_number','guardian','contact','status'],'students'));
  document.getElementById('exportPdfBtn')?.addEventListener('click',()=>exportTableToPdf(exportRows(),['name','admission_number','guardian','contact','status'],'Student List','students'));
  $(tableEl).on('click','.btn-edit-student',function(){openEditStudentModal(Number($(this).data('id')));});
  $(tableEl).on('click','.btn-delete-student',function(){deleteStudent(Number($(this).data('id')));});
  loadStudents();
}

/* ------------------------------------------------------------------- *
 * 10. TEACHERS CRUD — Django REST API
 * ------------------------------------------------------------------- */
let teachersData=[];
let teachersTable;
function teacherLabel(t){return t.full_name||t.teacher_name||t.user_email||'Name not provided';}
function teacherStatusText(v){return ({active:'Active',inactive:'Inactive',on_leave:'On Leave'})[v]||v;}
function teacherStatusBadge(v){const c={active:'badge-active',inactive:'badge-inactive',on_leave:'badge-leave'};return `<span class="badge-status ${c[v]||'badge-inactive'}">${teacherStatusText(v)}</span>`;}
function initTeachersPage(){
 const tableEl=document.getElementById('teachersTable');if(!tableEl||typeof $==='undefined')return;
 const editable=(role)=>['admin','super_admin'].includes(role);
 const row=(t,canEdit)=>[
  `<div><div class="fw-semibold">${studentEscape(teacherLabel(t))}</div><div class="small text-mute">${studentEscape(t.employee_id)}</div></div>`,
  studentEscape(t.designation||'—'),studentEscape(t.phone||'—'),teacherStatusBadge(t.employment_status),
  canEdit?`<div class="d-flex justify-content-end gap-1 no-print"><button class="btn btn-icon btn-outline-brand btn-sm btn-edit-teacher" data-id="${t.id}"><i class="fa-solid fa-pen"></i></button><button class="btn btn-icon btn-outline-brand btn-sm text-danger btn-delete-teacher" data-id="${t.id}"><i class="fa-solid fa-trash"></i></button></div>`:'<span class="small text-mute">View only</span>'
 ];
 function reset(){document.getElementById('teacherModalLabel').textContent='Add Teacher';document.getElementById('teacherForm').reset();document.getElementById('teacherIdField').value='';}
 function edit(id){
  const t=teachersData.find(x=>x.id===id);if(!t)return;
  document.getElementById('teacherModalLabel').textContent='Edit Teacher';document.getElementById('teacherIdField').value=t.id;
  document.getElementById('teachNameField').value=teacherLabel(t);document.getElementById('teachEmployeeField').value=t.employee_id||'';
  document.getElementById('teachDesignationField').value=t.designation||'';document.getElementById('teachQualificationField').value=t.qualification||'';
  document.getElementById('teachContactField').value=t.phone||'';document.getElementById('teachHireDateField').value=studentDate(t.hire_date);
  document.getElementById('teachStatusField').value=t.employment_status||'active';document.getElementById('teachAddressField').value=t.address||'';
  bootstrap.Modal.getOrCreateInstance(document.getElementById('teacherModal')).show();
 }
 function payload(){return {teacher_name:document.getElementById('teachNameField').value.trim(),employee_id:document.getElementById('teachEmployeeField').value.trim(),
  designation:document.getElementById('teachDesignationField').value.trim(),qualification:document.getElementById('teachQualificationField').value.trim(),
  phone:document.getElementById('teachContactField').value.trim(),hire_date:document.getElementById('teachHireDateField').value||null,
  employment_status:document.getElementById('teachStatusField').value,address:document.getElementById('teachAddressField').value.trim()};}
 async function reload(){const d=await apiRequestAll('/api/teachers/');teachersData=Array.isArray(d)?d:(d.results||[]);teachersTable.clear().rows.add(teachersData).draw();}
 async function load(){
  const body=tableEl.querySelector('tbody');body.innerHTML='<tr><td colspan="5" class="text-center py-4">Loading teachers…</td></tr>';
  try{
   const [d,me]=await Promise.all([apiRequestAll('/api/teachers/'),apiRequest('/api/auth/me/')]);teachersData=Array.isArray(d)?d:(d.results||[]);
   const canEdit=editable(me.role);document.getElementById('addTeacherBtn')?.classList.toggle('d-none',!canEdit);document.getElementById('saveTeacherBtn')?.classList.toggle('d-none',!canEdit);
   teachersTable=$(tableEl).DataTable({data:teachersData,columns:[{data:null},{data:null},{data:null},{data:null},{data:null,orderable:false}],
    columnDefs:[{targets:'_all',render:(v,type,t,meta)=>meta.col===3&&type!=='display'?t.employment_status:row(t,canEdit)[meta.col]}],
    pageLength:10,language:{emptyTable:'No teacher records found.',search:'',searchPlaceholder:'Search teachers…'},dom:`<'d-flex flex-wrap justify-content-between align-items-center mb-3'f>rt<'d-flex flex-wrap justify-content-between align-items-center mt-3'ip>`});
   if(!canEdit)teachersTable.columns(4).visible(false);
   document.getElementById('teacherStatusFilter')?.addEventListener('change',()=>{const v=document.getElementById('teacherStatusFilter').value;teachersTable.column(3).search(v?'^'+v+'$':'',true,false).draw();});
  }catch(err){body.innerHTML=`<tr><td colspan="5" class="text-danger text-center py-4">${studentEscape(err.message)}</td></tr>`;showToast('error',err.message);}
 }
 async function save(){
  const p=payload();if(!p.teacher_name||!p.employee_id){showToast('error','Teacher name and employee ID are required.');return;}
  const id=document.getElementById('teacherIdField').value,b=document.getElementById('saveTeacherBtn');b.disabled=true;
  try{await apiRequest(id?`/api/teachers/${id}/`:'/api/teachers/',{method:id?'PATCH':'POST',body:JSON.stringify(p)});
   await reload();bootstrap.Modal.getOrCreateInstance(document.getElementById('teacherModal')).hide();showToast('success',id?'Teacher updated.':'Teacher added.');
  }catch(err){showToast('error',err.message);}finally{b.disabled=false;}
 }
 async function remove(id){const t=teachersData.find(x=>x.id===id);if(!t||!(await confirmDelete(teacherLabel(t))))return;
  try{await apiRequest(`/api/teachers/${id}/`,{method:'DELETE'});await reload();showToast('success','Teacher deleted.');}catch(err){showToast('error',err.message);}}
 document.getElementById('addTeacherBtn')?.addEventListener('click',reset);document.getElementById('saveTeacherBtn')?.addEventListener('click',save);
 document.getElementById('printTeachersBtn')?.addEventListener('click',()=>window.print());
 const rows=()=>teachersData.map(t=>({name:teacherLabel(t),employee_id:t.employee_id,designation:t.designation,qualification:t.qualification,phone:t.phone,status:teacherStatusText(t.employment_status)}));
 document.getElementById('exportTeachersExcelBtn')?.addEventListener('click',()=>exportTableToExcel(rows(),['name','employee_id','designation','qualification','phone','status'],'teachers'));
 document.getElementById('exportTeachersPdfBtn')?.addEventListener('click',()=>exportTableToPdf(rows(),['name','employee_id','designation','qualification','phone','status'],'Teacher List','teachers'));
 $(tableEl).on('click','.btn-edit-teacher',function(){edit(Number($(this).data('id')));});
 $(tableEl).on('click','.btn-delete-teacher',function(){remove(Number($(this).data('id')));});
 load();
}

/* ------------------------------------------------------------------- *
 * 11. ATTENDANCE — live API, enrollments, save and reporting
 * ------------------------------------------------------------------- */
function initAttendancePage(){
 const list=document.getElementById('attendanceList');if(!list)return;
 const sectionSelect=document.getElementById('attClassSelect'),dateField=document.getElementById('attDateField');
 const report=document.getElementById('attendanceReport'),count=document.getElementById('attendanceCount');
 let sections=[],enrollments=[],existing=[],profile=null;
 const today=new Date();dateField.value=[today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-');
 const getRows=(d)=>Array.isArray(d)?d:(d.results||[]);
 const statusText={present:'Present',absent:'Absent',late:'Late',excused:'Excused'};
 const escape=studentEscape;
 function sectionTitle(s){return `${s.class_name||'Class'} — ${s.name} (${s.academic_year_name||''})`;}
 function render(){
  const map=new Map(existing.map(x=>[x.student,x]));
  list.innerHTML=enrollments.map(en=>{
   const old=map.get(en.student),value=old?.status||'present';
   return `<div class="attendance-row" data-student="${en.student}" style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:12px 0;border-bottom:1px solid var(--border-color,#e8eaf0)">
    <div class="flex-grow-1"><div class="fw-semibold">${escape(en.student_name||('Student '+en.admission_number))}</div><div class="small text-mute">${escape(en.admission_number||'')} · Roll ${escape(en.roll_number)}</div></div>
    <div class="att-choice d-flex flex-wrap gap-1">${Object.entries(statusText).map(([key,label])=>`<button type="button" class="btn btn-sm ${value===key?(key==='present'?'btn-teal':key==='absent'?'btn-brand':'btn-outline-brand'):'btn-outline-brand'}" data-status="${key}" aria-pressed="${value===key}">${label}</button>`).join('')}</div>
   </div>`;
  }).join('')||'<div class="text-center text-muted py-4">No active enrollments found for this section.</div>';
  count.textContent=enrollments.length+' students';
  list.querySelectorAll('.att-choice button').forEach(btn=>btn.addEventListener('click',()=>{
   const group=btn.parentElement;group.querySelectorAll('button').forEach(b=>{b.className='btn btn-sm btn-outline-brand';b.setAttribute('aria-pressed','false');});
   const key=btn.dataset.status;btn.className='btn btn-sm '+(key==='present'?'btn-teal':key==='absent'?'btn-brand':'btn-outline-brand');btn.setAttribute('aria-pressed','true');
  }));
 }
 async function loadSections(){
  const [me,data]=await Promise.all([apiRequest('/api/auth/me/'),apiRequest('/api/academics/sections/')]);profile=me;sections=getRows(data);
  if(me.role==='teacher'){
   const own=getRows(await apiRequestAll('/api/teachers/'));const teacherId=own[0]?.id;sections=sections.filter(s=>s.class_teacher===teacherId);
  }else if(!['admin','super_admin'].includes(me.role)){throw new Error('Your account does not have permission to manage attendance.');}
  sectionSelect.innerHTML='<option value="">Select a section</option>'+sections.map(s=>`<option value="${s.id}">${escape(sectionTitle(s))}</option>`).join('');
  if(sections.length===1)sectionSelect.value=String(sections[0].id);
 }
 async function loadAttendance(){
  const section=sectionSelect.value,date=dateField.value;if(!section||!date){showToast('error','Select a section and date.');return;}
  list.innerHTML='<div class="text-center text-muted py-4">Loading attendance…</div>';
  try{
   const [enr,records]=await Promise.all([apiRequest('/api/students/enrollments/?section='+encodeURIComponent(section)+'&status=active'),apiRequest('/api/attendance/?section='+encodeURIComponent(section)+'&date='+encodeURIComponent(date))]);
   enrollments=getRows(enr);existing=getRows(records);render();await loadReport();
  }catch(err){list.innerHTML=`<div class="text-danger py-3">${escape(err.message)}</div>`;showToast('error',err.message);}
 }
 async function saveAttendance(){
  const section=Number(sectionSelect.value),date=dateField.value;if(!section||!date||!enrollments.length){showToast('error','Load a section with students before saving.');return;}
  const btn=document.getElementById('saveAttendanceBtn');btn.disabled=true;let saved=0,failed=[];
  try{
   const oldMap=new Map(existing.map(x=>[x.student,x]));
   for(const en of enrollments){
    const row=list.querySelector(`.attendance-row[data-student="${en.student}"]`),selected=row?.querySelector('[aria-pressed="true"]');
    if(!selected){failed.push(en.admission_number);continue;}
    const payload={student:en.student,section,attendance_date:date,status:selected.dataset.status};
    try{const old=oldMap.get(en.student);await apiRequest(old?`/api/attendance/${old.id}/`:'/api/attendance/',{method:old?'PATCH':'POST',body:JSON.stringify(payload)});saved++;}
    catch(err){failed.push(en.admission_number+': '+err.message);}
   }
   showToast(failed.length?'warning':'success',`${saved} attendance record(s) saved.${failed.length?' '+failed.length+' failed.':''}`);
   await loadAttendance();
   if(failed.length)report.innerHTML='<div class="text-danger small">Could not save: '+failed.map(escape).join(', ')+'</div>';
  }catch(err){showToast('error',err.message);}finally{btn.disabled=false;}
 }
 async function loadReport(){
  const section=sectionSelect.value,date=dateField.value;if(!section||!date)return;
  try{const d=await apiRequest(`/api/attendance/report/?section=${encodeURIComponent(section)}&date=${encodeURIComponent(date)}`);
   report.innerHTML=`<div class="row g-3">${[['Total',d.total],['Present',d.present],['Absent',d.absent],['Late',d.late],['Excused',d.excused]].map(([k,v])=>`<div class="col-6 col-md"><div class="p-3 rounded border"><div class="small text-muted">${k}</div><div class="fs-4 fw-bold">${v}</div></div></div>`).join('')}</div>`;
  }catch(err){report.innerHTML=`<div class="text-muted small">${escape(err.message)}</div>`;}
 }
 document.getElementById('loadAttendanceBtn')?.addEventListener('click',loadAttendance);
 document.getElementById('saveAttendanceBtn')?.addEventListener('click',saveAttendance);
 document.getElementById('loadAttendanceReportBtn')?.addEventListener('click',loadReport);
 sectionSelect.addEventListener('change',loadAttendance);
 loadSections().then(()=>{if(sectionSelect.value)loadAttendance();}).catch(err=>{list.innerHTML=`<div class="text-danger py-3">${escape(err.message)}</div>`;showToast('error',err.message);});
}

/* ------------------------------------------------------------------- *
 * 12. SETTINGS PAGE
 * ------------------------------------------------------------------- */
function initSettingsPage() {
  const tabs = document.querySelectorAll('.settings-tab-link');
  if (!tabs.length) return;

  tabs.forEach((tab) => {
    tab.addEventListener('click', (event) => {
      event.preventDefault();
      tabs.forEach((item) => item.classList.remove('active'));
      tab.classList.add('active');
      document.querySelectorAll('.settings-pane').forEach((pane) => pane.classList.add('d-none'));
      document.getElementById(tab.dataset.pane)?.classList.remove('d-none');
    });
  });

  const profileForm = document.getElementById('profileForm');
  const passwordForm = document.getElementById('passwordForm');
  const notificationForm = document.getElementById('notificationForm');
  if (!profileForm && !passwordForm && !notificationForm) return;

  const setButtonBusy = (button, busy, label) => {
    if (!button) return;
    if (busy) {
      button.dataset.originalHtml = button.innerHTML;
      button.disabled = true;
      button.innerHTML = '<span class="btn-mini-spinner"></span> ' + label;
    } else {
      button.disabled = false;
      button.innerHTML = button.dataset.originalHtml || label;
    }
  };

  const showRequestError = (error) => showToast('error', error.message || 'Unable to save your changes.');

  async function loadSettings() {
    try {
      const profile = await apiRequest('/api/auth/profile/');
      document.getElementById('profileFirstName').value = profile.first_name || '';
      document.getElementById('profileLastName').value = profile.last_name || '';
      document.getElementById('profileEmail').value = profile.email || '';
      document.getElementById('profilePhone').value = profile.phone || '';
      document.getElementById('profileRole').value = (profile.role || '').replaceAll('_', ' ');
      document.getElementById('profileBio').value = profile.bio || '';
      document.getElementById('notifEmail').checked = !!profile.email_fee_notifications;
      document.getElementById('notifAttendance').checked = !!profile.attendance_summary_notifications;
      document.getElementById('notifSms').checked = !!profile.sms_notifications;
      const name = [profile.first_name, profile.last_name].filter(Boolean).join(' ') || profile.email;
      const nameTarget = document.getElementById('topbarUserName');
      const roleTarget = document.getElementById('topbarUserRole');
      if (nameTarget) nameTarget.textContent = name;
      if (roleTarget) roleTarget.textContent = (profile.role || 'account').replaceAll('_', ' ');
    } catch (error) {
      showRequestError(error);
      if (/sign in|session expired/i.test(error.message)) return;
      ['saveProfileBtn', 'savePasswordBtn', 'saveNotifBtn'].forEach((id) => {
        const button = document.getElementById(id);
        if (button) button.disabled = true;
      });
    }
  }

  profileForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = document.getElementById('saveProfileBtn');
    const payload = {
      first_name: document.getElementById('profileFirstName').value.trim(),
      last_name: document.getElementById('profileLastName').value.trim(),
      phone: document.getElementById('profilePhone').value.trim(),
      bio: document.getElementById('profileBio').value.trim(),
    };
    if (!payload.first_name) {
      showToast('error', 'First name is required.');
      return;
    }
    setButtonBusy(button, true, 'Saving…');
    try {
      const saved = await apiRequest('/api/auth/profile/', {
        method: 'PATCH',
        body: JSON.stringify(payload),
      });
      document.getElementById('profileFirstName').value = saved.first_name || '';
      document.getElementById('profileLastName').value = saved.last_name || '';
      showToast('success', 'Profile changes saved.');
    } catch (error) {
      showRequestError(error);
    } finally {
      setButtonBusy(button, false, 'Save Changes');
    }
  });

  passwordForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = document.getElementById('savePasswordBtn');
    const currentPassword = document.getElementById('currentPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    if (!currentPassword || !newPassword || !confirmPassword) {
      showToast('error', 'Complete all password fields.');
      return;
    }
    if (newPassword !== confirmPassword) {
      showToast('error', 'The new passwords do not match.');
      return;
    }
    setButtonBusy(button, true, 'Updating…');
    try {
      const result = await apiRequest('/api/auth/password/change/', {
        method: 'POST',
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
          confirm_password: confirmPassword,
        }),
      });
      passwordForm.reset();
      showToast('success', result.detail || 'Password changed. Please sign in again.');
      window.setTimeout(() => logout(), 1200);
    } catch (error) {
      showRequestError(error);
    } finally {
      setButtonBusy(button, false, 'Update Password');
    }
  });

  notificationForm?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const button = document.getElementById('saveNotifBtn');
    const payload = {
      email_fee_notifications: document.getElementById('notifEmail').checked,
      attendance_summary_notifications: document.getElementById('notifAttendance').checked,
      sms_notifications: document.getElementById('notifSms').checked,
    };
    setButtonBusy(button, true, 'Saving…');
    try {
      await apiRequest('/api/auth/profile/', {
        method: 'PATCH',
        body: JSON.stringify(payload),
      });
      showToast('success', 'Notification preferences saved.');
    } catch (error) {
      showRequestError(error);
    } finally {
      setButtonBusy(button, false, 'Save Preferences');
    }
  });

  loadSettings();
}

/* ------------------------------------------------------------------- *
 * 13. FEE MANAGEMENT — structures, invoices, payments and report
 * ------------------------------------------------------------------- */
function initFeesPage(){
 const root=document.getElementById('feeSummary');if(!root)return;
 const getRows=d=>Array.isArray(d)?d:(d.results||[]), money=v=>'৳ '+Number(v||0).toLocaleString('en-BD',{minimumFractionDigits:2,maximumFractionDigits:2});
 const safe=studentEscape, staffRoles=['admin','super_admin','accountant'];
 let me,structures=[],invoices=[],payments=[],students=[];
 const setOptions=(id,items,placeholder,render)=>{const el=document.getElementById(id);if(el)el.innerHTML='<option value="">'+placeholder+'</option>'+items.map(render).join('');};
 function summary(report){root.innerHTML=[['Total Invoiced',report.total_invoiced],['Collected',report.total_collected],['Outstanding',report.total_outstanding],['Payments',report.payment_count]].map(([k,v])=>`<div class="col-6 col-lg-3"><div class="glass-card p-3"><div class="small text-muted">${k}</div><div class="fs-4 fw-bold">${k==='Payments'?v:money(v)}</div></div></div>`).join('');}
 function renderStructures(){document.getElementById('feeStructuresBody').innerHTML=structures.map(x=>`<tr><td>${safe(x.title)}</td><td>${safe(x.fee_type)}</td><td>${safe(x.school_class_name)}</td><td>${safe(x.academic_year_name)}</td><td>${money(x.amount)}</td><td>${x.is_active?'Yes':'No'}</td></tr>`).join('')||'<tr><td colspan="6">No fee structures found.</td></tr>';
  setOptions('invoiceStructure',structures.filter(x=>x.is_active),'Choose fee structure',x=>`<option value="${x.id}">${safe(x.title)} — ${safe(x.school_class_name)} (${money(x.amount)})</option>`);}
 function renderInvoices(){document.getElementById('invoicesBody').innerHTML=invoices.map(x=>`<tr><td>${safe(x.student_name||x.admission_number||('Student #'+x.student))}<div class="small text-muted">${safe(x.admission_number||'')}</div></td><td>${safe(x.fee_title)}</td><td>${safe(x.billing_month)}</td><td>${money(x.amount_due)}</td><td>${money(x.total_paid)}</td><td>${money(x.balance_due)}</td><td><span class="badge-status ${x.status==='paid'?'badge-active':x.status==='overdue'?'badge-inactive':'badge-leave'}">${safe(x.status)}</span></td></tr>`).join('')||'<tr><td colspan="7">No invoices found.</td></tr>';
  setOptions('paymentInvoice',invoices.filter(x=>Number(x.balance_due)>0),'Choose outstanding invoice',x=>`<option value="${x.id}">#${x.id} · ${safe(x.student_name||x.admission_number||('Student '+x.student))} · ${money(x.balance_due)} due</option>`);}
 function renderPayments(){document.getElementById('paymentsBody').innerHTML=payments.map(x=>`<tr><td>${safe(x.receipt_number)}</td><td>${safe(x.student_name||x.admission_number||'—')}</td><td>${money(x.amount)}</td><td>${safe(x.payment_method)}</td><td>${safe(String(x.paid_at||'').replace('T',' ').slice(0,16))}</td></tr>`).join('')||'<tr><td colspan="5">No payment records found.</td></tr>';}
 async function load(){
  try{
   me=await apiRequest('/api/auth/me/');const staff=staffRoles.includes(me.role);
   ['feeStructureForm','invoiceForm','paymentForm'].forEach(id=>document.getElementById(id)?.classList.toggle('d-none',!staff));
   const structurePromise=apiRequestAll('/api/fees/structures/');
   const invoicePromise=me.role==='student'?apiRequestAll('/api/fees/invoices/'):staff?apiRequestAll('/api/fees/invoices/'):Promise.resolve([]);
   const paymentPromise=me.role==='student'?apiRequestAll('/api/fees/payments/'):staff?apiRequestAll('/api/fees/payments/'):Promise.resolve([]);
   const requests=[structurePromise,invoicePromise,paymentPromise];
   if(staff)requests.push(apiRequest('/api/fees/reports/summary/'),apiRequest('/api/fees/students/'),apiRequestAll('/api/academics/classes/'),apiRequestAll('/api/academics/years/'));
   const data=await Promise.all(requests);structures=getRows(data[0]);invoices=getRows(data[1]);payments=getRows(data[2]);
   renderStructures();renderInvoices();renderPayments();
   if(staff){
    summary(data[3]);students=getRows(data[4]);
    setOptions('invoiceStudent',students,'Choose student',x=>`<option value="${x.id}">${safe(x.admission_number)} — ${safe(x.student_name||'Name not provided')}</option>`);
    setOptions('feeClass',getRows(data[5]),'Choose class',x=>`<option value="${x.id}">${safe(x.name)}</option>`);
    setOptions('feeYear',getRows(data[6]),'Choose year',x=>`<option value="${x.id}">${safe(x.name)}</option>`);
    document.getElementById('feeReport').innerHTML=`<div class="row g-3"><div class="col-md-3">Invoiced: <strong>${money(data[3].total_invoiced)}</strong></div><div class="col-md-3">Collected: <strong>${money(data[3].total_collected)}</strong></div><div class="col-md-3">Outstanding: <strong>${money(data[3].total_outstanding)}</strong></div><div class="col-md-3">Payment count: <strong>${data[3].payment_count}</strong></div></div><hr><div class="table-responsive"><table class="table"><thead><tr><th>Month</th><th>Collected</th><th>Payments</th></tr></thead><tbody>${(data[3].monthly_collection||[]).map(x=>`<tr><td>${safe(x.month)}</td><td>${money(x.total)}</td><td>${x.payment_count}</td></tr>`).join('')||'<tr><td colspan="3">No collections in selected range.</td></tr>'}</tbody></table></div>`;
   }else{root.innerHTML='';document.getElementById('feeReport').textContent=me.role==='student'?'Fee reports are restricted to authorized fee staff.':'Your role can view fee structures only.';}
  }catch(err){showToast('error',err.message);document.getElementById('feeReport').textContent=err.message;}
 }
 document.getElementById('feeType')?.addEventListener('change',()=>document.getElementById('feeDueDayWrap').classList.toggle('d-none',document.getElementById('feeType').value!=='monthly'));
 document.getElementById('feeStructureForm')?.addEventListener('submit',async e=>{e.preventDefault();const p={title:document.getElementById('feeTitle').value.trim(),fee_type:document.getElementById('feeType').value,school_class:Number(document.getElementById('feeClass').value),academic_year:Number(document.getElementById('feeYear').value),amount:document.getElementById('feeAmount').value,due_day:document.getElementById('feeType').value==='monthly'?Number(document.getElementById('feeDueDay').value):null};
  try{await apiRequest('/api/fees/structures/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Fee structure created.');}catch(err){showToast('error',err.message);}});
 document.getElementById('invoiceForm')?.addEventListener('submit',async e=>{e.preventDefault();const month=document.getElementById('invoiceMonth').value;const p={student:Number(document.getElementById('invoiceStudent').value),fee_structure:Number(document.getElementById('invoiceStructure').value),billing_month:month+'-01',due_date:document.getElementById('invoiceDueDate').value,amount_due:document.getElementById('invoiceAmount').value||undefined};
  try{await apiRequest('/api/fees/invoices/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Invoice created.');}catch(err){showToast('error',err.message);}});
 document.getElementById('paymentForm')?.addEventListener('submit',async e=>{e.preventDefault();const p={invoice:Number(document.getElementById('paymentInvoice').value),amount:document.getElementById('paymentAmount').value,payment_method:document.getElementById('paymentMethod').value,transaction_reference:document.getElementById('paymentReference').value.trim()||null};
  try{await apiRequest('/api/fees/payments/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Payment recorded.');}catch(err){showToast('error',err.message);}});
 document.getElementById('refreshFeesBtn')?.addEventListener('click',load);load();
}

/* ------------------------------------------------------------------- *
 * 14. EXAMINATIONS — schedules, marks, grades and reports
 * ------------------------------------------------------------------- */
function initExaminationsPage(){
 const examsBody=document.getElementById('examsBody');if(!examsBody)return;
 const safe=studentEscape,getRows=d=>Array.isArray(d)?d:(d.results||[]);
 let me,exams=[],subjects=[],schedules=[],results=[],years=[],classes=[],enrollments=[];
 const adminRoles=['admin','super_admin'];
 const setOptions=(id,items,placeholder,render)=>{const el=document.getElementById(id);if(el)el.innerHTML='<option value="">'+placeholder+'</option>'+items.map(render).join('');};
 async function loadEnrollmentsForSelected(){
  const sub=schedules.find(x=>String(x.id)===document.getElementById('resultExamSubject').value);
  if(!sub){setOptions('resultStudent',[],'Choose student',()=> '');return;}
  try{
   enrollments=getRows(await apiRequest('/api/exams/students/?exam_subject='+encodeURIComponent(sub.id)));
   setOptions('resultStudent',enrollments,'Choose student',x=>`<option value="${x.id}">${safe(x.admission_number)} — ${safe(x.student_name||'Student')} (Roll ${safe(x.roll_number)})</option>`);
  }catch(err){setOptions('resultStudent',[],'No students available',()=> '');showToast('error',err.message);}
 }
 function render(){
  examsBody.innerHTML=exams.map(x=>`<tr><td>${safe(x.name)}</td><td>${safe(x.class_name)}</td><td>${safe(x.academic_year_name)}</td><td>${safe(x.start_date)} – ${safe(x.end_date)}</td><td>${safe(x.status)}</td><td><span class="badge-status ${x.results_published?'badge-active':'badge-inactive'}">${x.results_published?'Published':'Not published'}</span> ${adminRoles.includes(me.role)?`<button type="button" class="btn btn-sm btn-outline-brand ms-2" data-publish-id="${x.id}" data-published="${x.results_published?'true':'false'}">${x.results_published?'Unpublish':'Publish'}</button>`:''}</td></tr>`).join('')||'<tr><td colspan="6">No exams found.</td></tr>';
  document.getElementById('scheduleBody').innerHTML=schedules.map(x=>`<tr><td>${safe(x.exam_name)}</td><td>${safe(x.subject_name)}</td><td>${safe(x.exam_date)}</td><td>${safe(x.start_time||'—')} – ${safe(x.end_time||'—')}</td><td>${safe(x.max_marks)} / ${safe(x.pass_marks)}</td></tr>`).join('')||'<tr><td colspan="5">No subject schedules found.</td></tr>';
  document.getElementById('resultsBody').innerHTML=results.map(x=>`<tr><td>${safe(x.student_name||x.admission_number)}</td><td>${safe(x.exam_name)}</td><td>${safe(x.subject_name)}</td><td>${safe(x.marks_obtained)} / ${safe(x.max_marks)}</td><td>${safe(x.percentage)}%</td><td><strong>${safe(x.grade)}</strong></td><td>${safe(x.grade_point)}</td><td><span class="badge-status ${x.is_passed?'badge-active':'badge-inactive'}">${x.is_passed?'Passed':'Failed'}</span></td></tr>`).join('')||'<tr><td colspan="8">No results found.</td></tr>';
  const examOpts=exams.map(x=>`<option value="${x.id}">${safe(x.name)} — ${safe(x.class_name)}</option>`).join('');
  ['scheduleExam','reportExam'].forEach(id=>{const el=document.getElementById(id),val=el.value;el.innerHTML='<option value="">Choose exam</option>'+examOpts;if(val)el.value=val;});
  setOptions('scheduleSubject',subjects,'Choose subject',x=>`<option value="${x.id}">${safe(x.name)} (${safe(x.code)})</option>`);
  setOptions('resultExamSubject',schedules,'Choose scheduled subject',x=>`<option value="${x.id}">${safe(x.exam_name)} — ${safe(x.subject_name)}</option>`);
 }
 async function load(){
  try{
   me=await apiRequest('/api/auth/me/');const admin=adminRoles.includes(me.role),canEnter=admin||me.role==='teacher';
   ['examForm','examSubjectForm'].forEach(id=>document.getElementById(id).classList.toggle('d-none',!admin));
   document.getElementById('resultForm').classList.toggle('d-none',!canEnter);
   const req=[apiRequestAll('/api/exams/'),apiRequestAll('/api/exams/subjects/'),apiRequestAll('/api/exams/results/')];
   if(admin)req.push(apiRequestAll('/api/academics/years/'),apiRequestAll('/api/academics/classes/'),apiRequestAll('/api/academics/subjects/'));
   const d=await Promise.all(req);exams=getRows(d[0]);schedules=getRows(d[1]);results=getRows(d[2]);
   if(admin){years=getRows(d[3]);classes=getRows(d[4]);subjects=getRows(d[5]);setOptions('examYear',years,'Choose academic year',x=>`<option value="${x.id}">${safe(x.name)}</option>`);setOptions('examClass',classes,'Choose class',x=>`<option value="${x.id}">${safe(x.name)}</option>`);}
   else{subjects=getRows(await apiRequestAll('/api/academics/subjects/'));if(me.role==='teacher'){const own=getRows(await apiRequestAll('/api/teachers/'));const teacher=own[0];subjects=subjects.filter(x=>(x.teachers||[]).includes(teacher?.id));schedules=schedules.filter(x=>subjects.some(s=>s.id===x.subject));results=results.filter(x=>schedules.some(s=>s.id===x.exam_subject));}}
   render();
   if(me.role==='student'){document.getElementById('examReport').textContent='Result reports are available to administrators and assigned teachers.';document.getElementById('resultForm').classList.add('d-none');}
  }catch(err){showToast('error',err.message);examsBody.innerHTML=`<tr><td colspan="5" class="text-danger">${safe(err.message)}</td></tr>`;}
 }
 document.getElementById('examForm')?.addEventListener('submit',async e=>{e.preventDefault();const p={name:document.getElementById('examName').value.trim(),exam_type:document.getElementById('examType').value,academic_year:Number(document.getElementById('examYear').value),school_class:Number(document.getElementById('examClass').value),start_date:document.getElementById('examStart').value,end_date:document.getElementById('examEnd').value};
  try{await apiRequest('/api/exams/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Exam created.');}catch(err){showToast('error',err.message);}});
 document.getElementById('examSubjectForm')?.addEventListener('submit',async e=>{e.preventDefault();const p={exam:Number(document.getElementById('scheduleExam').value),subject:Number(document.getElementById('scheduleSubject').value),exam_date:document.getElementById('scheduleDate').value,start_time:document.getElementById('scheduleStart').value||null,end_time:document.getElementById('scheduleEnd').value||null,max_marks:document.getElementById('scheduleMax').value,pass_marks:document.getElementById('schedulePass').value};
  try{await apiRequest('/api/exams/subjects/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Subject scheduled.');}catch(err){showToast('error',err.message);}});
 document.getElementById('resultExamSubject')?.addEventListener('change',loadEnrollmentsForSelected);
 document.getElementById('resultForm')?.addEventListener('submit',async e=>{e.preventDefault();const p={exam_subject:Number(document.getElementById('resultExamSubject').value),student:Number(document.getElementById('resultStudent').value),marks_obtained:document.getElementById('resultMarks').value,remarks:document.getElementById('resultRemarks').value.trim()};
  try{await apiRequest('/api/exams/results/',{method:'POST',body:JSON.stringify(p)});e.target.reset();await load();showToast('success','Marks saved. Grade and GPA calculated automatically.');}catch(err){showToast('error',err.message);}});
 async function loadReport(){const id=document.getElementById('reportExam').value;if(!id)return;try{const d=await apiRequest(`/api/exams/${id}/report/`);document.getElementById('examReport').innerHTML=`<div class="fw-semibold mb-2">${safe(d.exam_name)}</div><div class="table-responsive"><table class="table"><thead><tr><th>Subject</th><th>Students</th><th>Passed</th><th>Failed</th><th>Average</th><th>Highest</th><th>Lowest</th></tr></thead><tbody>${(d.subjects||[]).map(x=>`<tr><td>${safe(x.subject)}</td><td>${x.total_students}</td><td>${x.passed}</td><td>${x.failed}</td><td>${safe(x.average_marks)}</td><td>${safe(x.highest_marks??'—')}</td><td>${safe(x.lowest_marks??'—')}</td></tr>`).join('')||'<tr><td colspan="7">No result records.</td></tr>'}</tbody></table></div>`;}catch(err){document.getElementById('examReport').textContent=err.message;}}

 examsBody.addEventListener('click',async event=>{
  const button=event.target.closest('[data-publish-id]');if(!button)return;
  const examId=button.dataset.publishId,publish=button.dataset.published!=='true';
  button.disabled=true;
  try{
   await apiRequest('/api/exams/'+examId+'/',{method:'PATCH',body:JSON.stringify({results_published:publish})});
   await load();showToast('success',publish?'Exam results published.':'Exam results unpublished.');
  }catch(error){button.disabled=false;showToast('error',error.message);}
 });
 document.getElementById('reportExam')?.addEventListener('change',loadReport);document.getElementById('refreshExamsBtn')?.addEventListener('click',load);load();
}

/* ------------------------------------------------------------------- *
 * EXPORT HELPERS (Excel / PDF) — shared by Students & Teachers pages
 * ------------------------------------------------------------------- */
function exportTableToExcel(dataArr, fields, filenamePrefix) {
  if (typeof XLSX === 'undefined') { showToast('error', 'Excel library not loaded'); return; }
  const rows = dataArr.map((item) => {
    const row = {};
    fields.forEach((f) => (row[f] = item[f]));
    return row;
  });
  const ws = XLSX.utils.json_to_sheet(rows);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Sheet1');
  XLSX.writeFile(wb, `${filenamePrefix}-${Date.now()}.xlsx`);
  showToast('success', 'Excel file exported');
}

function exportTableToPdf(dataArr, fields, title, filenamePrefix) {
  if (typeof window.jspdf === 'undefined') { showToast('error', 'PDF library not loaded'); return; }
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF();
  doc.setFontSize(14);
  doc.text(title, 14, 16);
  doc.autoTable({
    startY: 22,
    head: [fields.map((f) => f.charAt(0).toUpperCase() + f.slice(1))],
    body: dataArr.map((item) => fields.map((f) => item[f])),
    styles: { fontSize: 9 },
    headStyles: { fillColor: [31, 44, 107] },
  });
  doc.save(`${filenamePrefix}-${Date.now()}.pdf`);
  showToast('success', 'PDF exported');
}

/* ------------------------------------------------------------------- *
 * BOOTSTRAP: run everything once the DOM is ready
 * ------------------------------------------------------------------- */
document.addEventListener('DOMContentLoaded', () => {
  buildSidebar();
  buildTopbar();
  initShellInteractions();
  initPageLoader();
  if (typeof AOS !== 'undefined') AOS.init({ duration: 600, once: true, offset: 30 });

  initLoginForm();
  initPasswordResetForms();
  initDashboardPage();
  document.querySelectorAll('[data-logout]').forEach((link) => link.addEventListener('click', (event) => {
    event.preventDefault();
    logout();
  }));

  animateStatCounters();
  buildIncomeExpenseChart();
  buildPerformanceChart();
  buildAttendanceDonut();
  buildMiniCalendar();

  initStudentsPage();
  initTeachersPage();
  initAttendancePage();
  initFeesPage();
  initExaminationsPage();
  initSettingsPage();
});
