// First-party, cookie-free page-load measurement. No Google tag or visitor ID.
const PREFERENCE_KEY = "bettor_analytics_consent_v1"; // preserve earlier declines
const PRODUCTION_DOMAIN = "bettor.studio";
const PRODUCTION_HOSTS = new Set([PRODUCTION_DOMAIN, `www.${PRODUCTION_DOMAIN}`]);
const PAGES = new Map([["/", "picks"], ["/supported-leagues", "leagues"], ["/privacy.html", "privacy"]]);

function browserOptOut() {
  return navigator.globalPrivacyControl === true ||
    navigator.doNotTrack === "1" || window.doNotTrack === "1";
}

function storedOptOut() {
  try {
    return localStorage.getItem(PREFERENCE_KEY) === "denied";
  } catch {
    // If preference storage is inaccessible, err on the side of privacy.
    return true;
  }
}

function removeOldGoogleCookies() {
  // Remove old GA cookies from this site; never send or retain their values.
  for (const entry of document.cookie.split(";")) {
    const name = entry.split("=")[0].trim();
    if (name !== "_ga" && !/^_ga_[A-Za-z0-9_]+$/.test(name)) continue;
    const expired = `${name}=; Max-Age=0; path=/; SameSite=Lax; Secure`;
    document.cookie = expired;
    document.cookie = expired + `; domain=${PRODUCTION_DOMAIN}`;
  }
}

function initAnalytics() {
  if (!PRODUCTION_HOSTS.has(location.hostname)) return;
  try { removeOldGoogleCookies(); } catch { /* Storage restrictions are fine. */ }
  const toggle = document.getElementById("analytics-settings");
  const status = document.getElementById("analytics-status");

  function syncPreference() {
    if (!toggle) return;
    const blocked = browserOptOut() || storedOptOut();
    toggle.hidden = false;
    toggle.disabled = browserOptOut();
    toggle.textContent = blocked ? "Enable page view counts" : "Opt out of page view counts";
    if (status) status.textContent = browserOptOut()
      ? "Your browser privacy preference is respected."
      : blocked ? "Page view counts are disabled for this browser."
        : "Page view counts are enabled for this browser.";
  }
  syncPreference();
  toggle?.addEventListener("click", () => {
    try {
      localStorage.setItem(PREFERENCE_KEY, storedOptOut() ? "granted" : "denied");
    } catch { /* No analytics when preferences cannot be read. */ }
    syncPreference();
  });
  window.addEventListener("storage", syncPreference);

  const page = PAGES.get(location.pathname);
  let sent = false;
  function countVisiblePage() {
    if (sent || !page || document.visibilityState !== "visible" || browserOptOut() || storedOptOut()) return;
    sent = true;
    // The request explicitly omits cookies and referrer. Page is a fixed label.
    fetch(`/api/analytics/pageview?page=${page}`, {
      method: "POST",
      credentials: "omit",
      referrerPolicy: "no-referrer",
      cache: "no-store",
      keepalive: true,
    }).catch(() => {}); // Never interfere with the site if measurement fails.
  }
  document.addEventListener("visibilitychange", countVisiblePage);
  countVisiblePage();
}

initAnalytics();
