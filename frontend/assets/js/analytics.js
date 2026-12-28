// Google Analytics 4: load only after an affirmative visitor choice.
const MEASUREMENT_ID = "G-LSRTXE7W5J";
const CONSENT_KEY = "bettor_analytics_consent_v1";
const PRODUCTION_DOMAIN = "bettor.studio";
const PRODUCTION_HOSTS = new Set([PRODUCTION_DOMAIN, `www.${PRODUCTION_DOMAIN}`]);
const isProduction = PRODUCTION_HOSTS.has(window.location.hostname);
const disabledKey = `ga-disable-${MEASUREMENT_ID}`;
let started = false;
let consent = null;

function readConsent() {
  try {
    const value = window.localStorage.getItem(CONSENT_KEY);
    return value === "granted" || value === "denied" ? value : null;
  } catch {
    return null;
  }
}

function saveConsent(value) {
  consent = value;
  try {
    window.localStorage.setItem(CONSENT_KEY, value);
  } catch {
    // A blocked storage API should not prevent using the website.
  }
}

function sanitizedPageLocation() {
  return window.location.origin + window.location.pathname;
}

function sanitizedReferrer() {
  try {
    return document.referrer ? new URL(document.referrer).origin : "";
  } catch {
    return "";
  }
}

function startAnalytics() {
  if (!isProduction || consent !== "granted" || started) return;
  started = true;
  window[disabledKey] = false;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("config", MEASUREMENT_ID, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    send_page_view: false,
    page_location: sanitizedPageLocation(),
    page_referrer: sanitizedReferrer(),
  });
  window.gtag("event", "page_view", {
    page_location: sanitizedPageLocation(),
    page_referrer: sanitizedReferrer(),
  });
  const tag = document.createElement("script");
  tag.async = true;
  tag.src = `https://www.googletagmanager.com/gtag/js?id=${MEASUREMENT_ID}`;
  document.head.appendChild(tag);
}

function clearAnalyticsCookies() {
  for (const entry of document.cookie.split(";")) {
    const name = entry.split("=")[0].trim();
    if (name !== "_ga" && !name.startsWith("_ga_")) continue;
    const expired = `${name}=; Max-Age=0; path=/; SameSite=Lax`;
    document.cookie = expired;
    if (isProduction) {
      document.cookie = expired + `; domain=${PRODUCTION_DOMAIN}`;
    }
  }
}

// Only count a generic pick-detail view, never event IDs, teams, odds, or selections.
export function trackPicksView() {
  if (isProduction && consent === "granted" && started) {
    window.gtag("event", "view_game_picks");
  }
}

function initAnalytics() {
  if (!isProduction) return;
  const panel = document.getElementById("analytics-consent");
  const settings = document.getElementById("analytics-settings");
  const accept = document.getElementById("analytics-accept");
  const decline = document.getElementById("analytics-decline");
  if (!panel || !settings || !accept || !decline) return;

  consent = readConsent();
  panel.hidden = consent !== null;
  settings.hidden = false;
  if (consent === "granted") startAnalytics();
  else window[disabledKey] = true;

  settings.addEventListener("click", () => {
    panel.hidden = false;
    panel.scrollIntoView({ block: "nearest" });
    accept.focus();
  });

  accept.addEventListener("click", () => {
    saveConsent("granted");
    panel.hidden = true;
    startAnalytics();
    settings.focus({ preventScroll: true });
  });

  decline.addEventListener("click", () => {
    saveConsent("denied");
    window[disabledKey] = true;
    clearAnalyticsCookies();
    panel.hidden = true;
    if (started) window.location.reload(); // remove the already loaded tag
    else settings.focus({ preventScroll: true });
  });

  window.addEventListener("storage", (event) => {
    if (event.key !== CONSENT_KEY && event.key !== null) return;
    const next = readConsent();
    if (next === consent) return;
    consent = next;
    if (next === "granted") {
      panel.hidden = true;
      startAnalytics();
    } else {
      window[disabledKey] = true;
      clearAnalyticsCookies();
      if (started) window.location.reload();
      else panel.hidden = next !== null;
    }
  });
}

initAnalytics();
