/* ============================================================
   CS PLATFORM — MAIN JAVASCRIPT
   Handles: API calls, UI interactions, progress tracking,
            form submissions, modals, toasts, navigation
   ============================================================ */

'use strict';

// ── Constants ─────────────────────────────────────────────────
const API_BASE = '/api';

// ── DOM Helpers ───────────────────────────────────────────────
const $ = (sel, ctx = document) => ctx.querySelector(sel);
const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];
const el = (tag, attrs = {}, ...children) => {
  const e = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2).toLowerCase(), v);
    else e.setAttribute(k, v);
  });
  children.flat().forEach(c => e.append(typeof c === 'string' ? document.createTextNode(c) : c));
  return e;
};

// ── Toast Notifications ────────────────────────────────────────
const Toast = (() => {
  let container;
  const init = () => {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  };
  const show = (msg, type = 'success', duration = 3500) => {
    if (!container) init();
    const icon = type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ';
    const toast = el('div', { class: `toast toast--${type}` },
      el('span', { class: 'toast__icon' }, icon),
      el('span', {}, msg)
    );
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(20px)';
      toast.style.transition = 'all 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, duration);
  };
  return { show, success: m => show(m, 'success'), error: m => show(m, 'error') };
})();


// ── API Helpers ───────────────────────────────────────────────
async function apiGet(path) {
  const res = await fetch(API_BASE + path);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  });
  return res.json();
}

async function apiDelete(path) {
  const res = await fetch(path, { method: 'POST' });
  return res.json();
}


// ── Navigation: Mobile Menu ────────────────────────────────────
function initMobileMenu() {
  const toggle = $('.nav__menu-toggle');
  const links  = $('.nav__links');
  if (!toggle || !links) return;
  toggle.addEventListener('click', () => {
    const open = links.style.display === 'flex';
    links.style.display = open ? '' : 'flex';
    links.style.flexDirection = 'column';
    links.style.position = 'absolute';
    links.style.top = '64px';
    links.style.left = '0'; links.style.right = '0';
    links.style.background = 'var(--bg-2)';
    links.style.padding = '12px 24px';
    links.style.borderBottom = '1px solid var(--border)';
    toggle.innerHTML = open ? '☰' : '✕';
  });
}


// ── Active Nav Link ────────────────────────────────────────────
function setActiveNavLink() {
  const path = window.location.pathname;
  $$('.nav__links a').forEach(a => {
    if (a.getAttribute('href') === path ||
        (path.startsWith(a.getAttribute('href')) && a.getAttribute('href') !== '/')) {
      a.classList.add('active');
    }
  });
}


// ── Modals ────────────────────────────────────────────────────
function initModals() {
  $$('.modal-overlay').forEach(overlay => {
    // Close on overlay click
    overlay.addEventListener('click', e => {
      if (e.target === overlay) closeModal(overlay.id);
    });
    // Close button
    const closeBtn = overlay.querySelector('.modal__close');
    if (closeBtn) closeBtn.addEventListener('click', () => closeModal(overlay.id));
  });
  // Open buttons
  $$('[data-modal]').forEach(btn => {
    btn.addEventListener('click', () => openModal(btn.dataset.modal));
  });
}

function openModal(id) {
  const overlay = document.getElementById(id);
  if (overlay) overlay.classList.add('open');
}

function closeModal(id) {
  const overlay = document.getElementById(id);
  if (overlay) overlay.classList.remove('open');
}

window.openModal  = openModal;
window.closeModal = closeModal;


// ── AJAX Form Submission ───────────────────────────────────────
function initAjaxForms() {
  $$('[data-ajax-form]').forEach(form => {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = form.querySelector('[type="submit"]');
      const originalText = btn?.textContent;
      if (btn) { btn.disabled = true; btn.textContent = 'Saving…'; }

      const formData = new FormData(form);
      const body = {};
      formData.forEach((val, key) => {
        if (form.elements[key]?.type === 'checkbox') {
          body[key] = form.elements[key].checked;
        } else {
          body[key] = val;
        }
      });

      try {
        const res = await fetch(form.action, {
          method: form.method || 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body)
        });
        const data = await res.json();
        if (data.success) {
          Toast.success(form.dataset.successMsg || 'Saved successfully!');
          if (data.redirect) { window.location.href = data.redirect; return; }
          if (form.dataset.reload) window.location.reload();
        } else {
          Toast.error(data.message || 'Something went wrong.');
        }
      } catch (err) {
        Toast.error('Network error. Please try again.');
      } finally {
        if (btn) { btn.disabled = false; btn.textContent = originalText; }
      }
    });
  });
}


// ── Delete Confirmations ───────────────────────────────────────
function initDeleteButtons() {
  $$('[data-delete]').forEach(btn => {
    btn.addEventListener('click', async e => {
      e.preventDefault();
      const label = btn.dataset.label || 'this item';
      if (!confirm(`Delete ${label}? This cannot be undone.`)) return;

      btn.disabled = true;
      try {
        const data = await apiPost(btn.dataset.delete, {});
        if (data.success) {
          Toast.success('Deleted successfully.');
          const row = btn.closest('tr') || btn.closest('[data-deletable]');
          if (row) {
            row.style.opacity = '0';
            row.style.transform = 'translateX(-10px)';
            row.style.transition = 'all 0.3s ease';
            setTimeout(() => row.remove(), 300);
          } else {
            setTimeout(() => window.location.reload(), 500);
          }
        } else {
          Toast.error('Failed to delete.');
          btn.disabled = false;
        }
      } catch {
        Toast.error('Network error.');
        btn.disabled = false;
      }
    });
  });
}


// ── Progress Tracking ──────────────────────────────────────────
function initLessonProgress() {
  const progressData = window._lessonProgress;
  if (!progressData) return;

  const { moduleId, lessonId } = progressData;

  // Mark lesson as viewed on load
  apiPost('/api/progress/update', { module_id: moduleId, lesson_id: lessonId })
    .then(data => {
      if (data.success) {
        const bar = document.getElementById('lesson-progress-fill');
        const pct = document.getElementById('lesson-progress-pct');
        if (bar) bar.style.width = data.completion_percentage + '%';
        if (pct) pct.textContent = data.completion_percentage + '%';
      }
    })
    .catch(() => {}); // Silent fail if not logged in
}


// ── Animated Progress Bars ─────────────────────────────────────
function animateProgressBars() {
  const bars = $$('.progress-bar__fill[data-pct]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const bar = entry.target;
        const pct = parseFloat(bar.dataset.pct) || 0;
        setTimeout(() => { bar.style.width = pct + '%'; }, 100);
        observer.unobserve(bar);
      }
    });
  }, { threshold: 0.2 });
  bars.forEach(bar => {
    bar.style.width = '0%';
    observer.observe(bar);
  });
}


// ── Track Card Colours ─────────────────────────────────────────
function initTrackCardColors() {
  $$('.track-card[data-color]').forEach(card => {
    card.style.setProperty('--card-color', card.dataset.color);
  });
}


// ── Dashboard Stats Animation ──────────────────────────────────
function animateCounters() {
  $$('[data-counter]').forEach(el => {
    const target = parseFloat(el.dataset.counter);
    const isFloat = String(target).includes('.');
    const duration = 1200;
    const start = performance.now();
    const animate = now => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const ease = 1 - Math.pow(1 - progress, 3);
      const current = target * ease;
      el.textContent = isFloat ? current.toFixed(1) + '%' : Math.round(current);
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  });
}


// ── Lesson Sidebar Scroll Tracking ────────────────────────────
function initLessonSidebar() {
  const items = $$('.lesson-nav-item[data-lesson-id]');
  if (!items.length) return;

  items.forEach(item => {
    item.addEventListener('click', () => {
      const href = item.dataset.href;
      if (href) window.location.href = href;
    });
  });
}


// ── Search / Filter ────────────────────────────────────────────
function initSearch() {
  const searchInput = $('#track-search');
  if (!searchInput) return;

  searchInput.addEventListener('input', () => {
    const query = searchInput.value.toLowerCase().trim();
    $$('.track-card').forEach(card => {
      const name = card.querySelector('.track-card__title')?.textContent.toLowerCase() || '';
      const desc = card.querySelector('.track-card__desc')?.textContent.toLowerCase() || '';
      card.style.display = (!query || name.includes(query) || desc.includes(query)) ? '' : 'none';
    });
  });

  // Admin table search
  const tableSearch = $('#table-search');
  if (!tableSearch) return;
  tableSearch.addEventListener('input', () => {
    const q = tableSearch.value.toLowerCase();
    $$('tbody tr').forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}


// ── Rich Text Editor (Simple, No Dependencies) ────────────────
function initRichTextEditor() {
  const editorEl = $('#rich-editor');
  const hiddenInput = $('#rich-editor-value');
  if (!editorEl || !hiddenInput) return;

  editorEl.innerHTML = hiddenInput.value || '';
  editorEl.addEventListener('input', () => {
    hiddenInput.value = editorEl.innerHTML;
  });

  // Toolbar buttons
  $$('[data-editor-cmd]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.preventDefault();
      const cmd = btn.dataset.editorCmd;
      const val = btn.dataset.editorVal || null;
      document.execCommand(cmd, false, val);
      editorEl.focus();
      hiddenInput.value = editorEl.innerHTML;
    });
  });
}


// ── Auth Forms ─────────────────────────────────────────────────
function initAuthForms() {
  const loginForm  = $('#login-form');
  const signupForm = $('#signup-form');

  if (loginForm) {
    loginForm.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = loginForm.querySelector('[type=submit]');
      btn.disabled = true; btn.textContent = 'Signing in…';

      const email    = $('#login-email').value;
      const password = $('#login-password').value;
      const remember = $('#login-remember')?.checked;

      try {
        const data = await apiPost('/login', { email, password, remember });
        if (data.success) window.location.href = data.redirect || '/';
        else {
          showFormError(loginForm, data.message || 'Invalid credentials');
          btn.disabled = false; btn.textContent = 'Sign In';
        }
      } catch {
        showFormError(loginForm, 'Network error. Please try again.');
        btn.disabled = false; btn.textContent = 'Sign In';
      }
    });
  }

  if (signupForm) {
    signupForm.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = signupForm.querySelector('[type=submit]');

      const name     = $('#signup-name').value.trim();
      const email    = $('#signup-email').value.trim();
      const password = $('#signup-password').value;
      const confirm  = $('#signup-confirm')?.value;

      if (password !== confirm) { showFormError(signupForm, 'Passwords do not match'); return; }
      if (password.length < 8)  { showFormError(signupForm, 'Password must be at least 8 characters'); return; }

      btn.disabled = true; btn.textContent = 'Creating account…';
      try {
        const data = await apiPost('/signup', { name, email, password });
        if (data.success) window.location.href = data.redirect || '/';
        else {
          showFormError(signupForm, data.message || 'Signup failed');
          btn.disabled = false; btn.textContent = 'Create Account';
        }
      } catch {
        showFormError(signupForm, 'Network error. Please try again.');
        btn.disabled = false; btn.textContent = 'Create Account';
      }
    });
  }
}

function showFormError(form, msg) {
  let errEl = form.querySelector('.form-error--global');
  if (!errEl) {
    errEl = el('div', { class: 'alert alert--danger form-error--global' }, msg);
    form.prepend(errEl);
  } else {
    errEl.textContent = msg;
  }
}


// ── Staggered Entrance Animations ─────────────────────────────
function initEntranceAnimations() {
  const style = document.createElement('style');
  style.textContent = `
    .stagger-in { animation: fadeUp 0.5s ease both; }
    @keyframes fadeUp { from { opacity:0; transform:translateY(20px); } to { opacity:1; transform:translateY(0); } }
  `;
  document.head.appendChild(style);

  const items = $$('.track-card, .module-card, .article-card, .stat-card');
  const observer = new IntersectionObserver(entries => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        const delay = Array.from(items).indexOf(entry.target) * 60;
        entry.target.style.animationDelay = delay + 'ms';
        entry.target.classList.add('stagger-in');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });
  items.forEach(item => observer.observe(item));
}


// ── Admin: Role Toggle ─────────────────────────────────────────
function initRoleToggles() {
  $$('[data-toggle-role]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const userId = btn.dataset.toggleRole;
      btn.disabled = true;
      try {
        const data = await apiPost(`/admin/users/${userId}/toggle-role`, {});
        if (data.success) {
          btn.textContent = data.new_role === 'admin' ? 'Make Student' : 'Make Admin';
          const badge = btn.closest('tr')?.querySelector('.role-badge');
          if (badge) badge.textContent = data.new_role;
          Toast.success('Role updated.');
        }
      } catch { Toast.error('Failed to update role.'); }
      finally { btn.disabled = false; }
    });
  });
}


// ── Init All ──────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initMobileMenu();
  setActiveNavLink();
  initModals();
  initAjaxForms();
  initDeleteButtons();
  initLessonProgress();
  animateProgressBars();
  initTrackCardColors();
  initLessonSidebar();
  initSearch();
  initRichTextEditor();
  initAuthForms();
  initEntranceAnimations();
  initRoleToggles();

  // Run counter animations if dashboard stats are present
  if (document.querySelector('[data-counter]')) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting)) {
        animateCounters();
        observer.disconnect();
      }
    });
    document.querySelectorAll('.stat-card').forEach(c => observer.observe(c));
  }
});
