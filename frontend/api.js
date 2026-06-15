/*
 * CareerForge AI — shared frontend API utility.
 * Single source of truth for BASE_URL, JWT auth headers, and common UX helpers
 * (toasts, spinners, auth guard, date formatting). Imported by every page via
 * <script src="../api.js"></script> (or "api.js" from the frontend root).
 */

const BASE_URL = "http://localhost:8000/api/v1";

/* ---- token storage ---- */
function getToken() {
  return localStorage.getItem("cf_token");
}

function saveToken(token) {
  localStorage.setItem("cf_token", token);
}

function clearToken() {
  localStorage.removeItem("cf_token");
}

/* Resolve the absolute URL of login.html relative to this script's location so
 * redirects work from pages that live in nested sub-folders. */
const CF_SCRIPT_DIR = (() => {
  const s = document.currentScript;
  if (s && s.src) return s.src.replace(/[^/]*$/, "");
  return "";
})();

function loginUrl() {
  return CF_SCRIPT_DIR ? CF_SCRIPT_DIR + "login.html" : "login.html";
}

function redirectToLogin() {
  window.location.href = loginUrl();
}

/* JSON fetch wrapper. Adds the Bearer header, handles 401s, and surfaces
 * backend error details. Do NOT use for multipart uploads (see note below). */
async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  const res = await fetch(`${BASE_URL}${path}`, { ...options, headers });
  if (res.status === 401) {
    clearToken();
    redirectToLogin();
    return;
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(formatDetail(err.detail) || `HTTP ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

/* Multipart helper for file uploads. Content-Type is intentionally NOT set so
 * the browser adds the correct multipart boundary. */
async function apiUpload(path, formData, options = {}) {
  const token = getToken();
  const headers = {
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  const res = await fetch(`${BASE_URL}${path}`, {
    method: options.method || "POST",
    body: formData,
    headers,
  });
  if (res.status === 401) {
    clearToken();
    redirectToLogin();
    return;
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(formatDetail(err.detail) || `HTTP ${res.status}`);
  }
  return res.json();
}

/* FastAPI/Pydantic validation errors come back as an array of objects. */
function formatDetail(detail) {
  if (!detail) return "";
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((d) => (d && d.msg ? d.msg : JSON.stringify(d)))
      .join(", ");
  }
  return String(detail);
}

/* ---- auth guard ---- */
function requireAuth() {
  if (!getToken()) {
    redirectToLogin();
    return false;
  }
  return true;
}

function logout() {
  clearToken();
  redirectToLogin();
}

/* ---- date formatting ---- */
function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d.getTime())) return "";
  return d.toLocaleDateString();
}

/* ---- toast notifications ---- */
function ensureToastContainer() {
  let c = document.getElementById("cf-toast-container");
  if (!c) {
    c = document.createElement("div");
    c.id = "cf-toast-container";
    c.style.cssText =
      "position:fixed;bottom:24px;right:24px;z-index:9999;display:flex;flex-direction:column;gap:12px;max-width:360px;";
    document.body.appendChild(c);
  }
  return c;
}

function showToast(message, type = "error") {
  const c = ensureToastContainer();
  const toast = document.createElement("div");
  const accent = type === "success" ? "#f3d5a6" : "#ffb4ab";
  const bg = type === "success" ? "rgba(30,27,24,0.95)" : "rgba(45,20,20,0.95)";
  toast.style.cssText =
    `display:flex;align-items:flex-start;gap:10px;padding:14px 16px;border-radius:10px;` +
    `background:${bg};border:1px solid ${accent}55;color:#e8e1dc;` +
    `font-family:'Inter',sans-serif;font-size:14px;line-height:1.4;` +
    `box-shadow:0 8px 24px rgba(0,0,0,0.4);backdrop-filter:blur(8px);` +
    `opacity:0;transform:translateY(8px);transition:opacity .25s,transform .25s;`;
  const icon = document.createElement("span");
  icon.className = "material-symbols-outlined";
  icon.textContent = type === "success" ? "check_circle" : "error";
  icon.style.cssText = `color:${accent};font-size:20px;flex-shrink:0;`;
  const text = document.createElement("span");
  text.textContent = message;
  toast.appendChild(icon);
  toast.appendChild(text);
  c.appendChild(toast);
  requestAnimationFrame(() => {
    toast.style.opacity = "1";
    toast.style.transform = "translateY(0)";
  });
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(8px)";
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function toastError(err) {
  const msg = err && err.message ? err.message : String(err);
  showToast(msg, "error");
}

function toastSuccess(message) {
  showToast(message, "success");
}

/* ---- button loading state ---- */
function setLoading(btn, isLoading, loadingText = "Loading…") {
  if (!btn) return;
  if (isLoading) {
    if (!btn.dataset.originalHtml) btn.dataset.originalHtml = btn.innerHTML;
    btn.disabled = true;
    btn.dataset.loading = "true";
    btn.innerHTML =
      `<span class="cf-spinner" style="display:inline-block;width:14px;height:14px;` +
      `border:2px solid currentColor;border-right-color:transparent;border-radius:50%;` +
      `animation:cf-spin .6s linear infinite;vertical-align:middle;margin-right:8px;"></span>` +
      loadingText;
  } else {
    btn.disabled = false;
    delete btn.dataset.loading;
    if (btn.dataset.originalHtml) {
      btn.innerHTML = btn.dataset.originalHtml;
      delete btn.dataset.originalHtml;
    }
  }
}

/* Inject the spinner keyframes once. */
(function injectSpinnerKeyframes() {
  if (document.getElementById("cf-spinner-style")) return;
  const style = document.createElement("style");
  style.id = "cf-spinner-style";
  style.textContent =
    "@keyframes cf-spin{to{transform:rotate(360deg)}}" +
    ".cf-empty-state{display:flex;flex-direction:column;align-items:center;justify-content:center;" +
    "gap:8px;padding:32px;text-align:center;color:#998f83;font-family:'Inter',sans-serif;}";
  document.head.appendChild(style);
})();

/* Build a simple empty-state element. */
function emptyState(message, icon = "inbox") {
  const wrap = document.createElement("div");
  wrap.className = "cf-empty-state";
  wrap.innerHTML =
    `<span class="material-symbols-outlined" style="font-size:40px;color:#4d463b;">${icon}</span>` +
    `<p style="font-size:14px;">${message}</p>`;
  return wrap;
}

/*
 * Toggle a "Demo data — no live AI" badge inside `anchorEl`.
 * Used when an AI response has is_demo=true (DEMO_MODE on the backend).
 */
function setDemoBadge(anchorEl, isDemo) {
  if (!anchorEl) return;
  let badge = anchorEl.querySelector(".cf-demo-badge");
  if (!isDemo) {
    if (badge) badge.remove();
    return;
  }
  if (!badge) {
    badge = document.createElement("span");
    badge.className = "cf-demo-badge";
    badge.style.cssText =
      "display:inline-flex;align-items:center;gap:6px;margin:4px 0;padding:4px 10px;" +
      "border:1px solid #f3d5a6;border-radius:9999px;background:rgba(243,213,166,.12);" +
      "color:#f3d5a6;font-size:11px;letter-spacing:.04em;text-transform:uppercase;font-weight:600;";
    badge.innerHTML =
      '<span class="material-symbols-outlined" style="font-size:14px;">science</span>' +
      "Demo data — no live AI";
    anchorEl.prepend(badge);
  }
}
