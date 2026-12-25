/*
 * Interim analytics consent banner.
 *
 * Google's consent message (AdSense > Privacy & messaging) only shows once the site is approved
 * in AdSense. Until then, visitors in the EEA, the UK and Switzerland stay on "denied" and
 * Google Analytics reports nothing about them. This banner asks for consent to Google Analytics
 * only (advertising stays denied) and updates Google Consent Mode.
 *
 * - Shown only to visitors on a European time zone (the consent defaults in
 *   _includes/head/custom.html use Google's IP location; the browser has only its time zone).
 * - Not shown when Google's consent message is active: then that message handles everything,
 *   and any choice made here is cleared.
 * - The choice is stored in localStorage (myzhar_analytics_consent) and restored by step 1b of
 *   _includes/head/custom.html before the first hit; it expires after 6 months.
 * - Reopened by the "Privacy and cookie settings" button in the footer.
 * - Each choice is counted as a GoatCounter event (no personal data), to measure the accept rate.
 */
(function () {
  "use strict";

  var store = window.myzharAnalytics;
  if (!store || window.myzharIsBot) return;

  // EEA, UK and Switzerland time zones, including the EU outermost regions
  var EUROPE_TZ = /^(Europe\/|Atlantic\/(Canary|Madeira|Azores|Reykjavik|Faroe)$|Arctic\/Longyearbyen$|Asia\/(Nicosia|Famagusta)$|America\/(Guadeloupe|Martinique|Cayenne|Marigot|St_Barthelemy)$|Indian\/(Reunion|Mayotte)$)/;

  function inEuropeTimeZone() {
    try {
      var tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      return !tz || EUROPE_TZ.test(tz);
    } catch (e) {
      return true;  // unknown: ask
    }
  }

  // Calls back with true when Google's consent message (IAB TCF CMP) is loaded and applies here
  function googleCmpActive(callback) {
    if (typeof window.__tcfapi !== "function") return callback(false);
    var done = false;
    var timer = setTimeout(function () { if (!done) { done = true; callback(false); } }, 1500);
    try {
      window.__tcfapi("ping", 2, function (ping) {
        if (done) return;
        done = true;
        clearTimeout(timer);
        callback(!!(ping && ping.cmpLoaded && ping.gdprApplies !== false));
      });
    } catch (e) {
      if (!done) { done = true; clearTimeout(timer); callback(false); }
    }
  }

  function deleteAnalyticsCookies() {
    document.cookie.split(";").forEach(function (entry) {
      var name = entry.split("=")[0].trim();
      if (name === "_ga" || name.indexOf("_ga_") === 0) {
        var domains = ["", "; domain=" + location.hostname, "; domain=." + location.hostname.replace(/^www\./, "")];
        domains.forEach(function (domain) {
          document.cookie = name + "=; Max-Age=0; path=/" + domain;
        });
      }
    });
  }

  var banner = null;

  function choose(choice) {
    store.write(choice);
    if (typeof window.gtag === "function") window.gtag("consent", "update", { "analytics_storage": choice });
    if (choice === "denied") deleteAnalyticsCookies();
    if (window.goatcounter && typeof window.goatcounter.count === "function") {
      window.goatcounter.count({
        path: "consent/analytics-" + choice,
        title: "Analytics consent: " + (choice === "granted" ? "accepted" : "rejected"),
        event: true
      });
    }
    close();
  }

  function build() {
    banner = document.createElement("div");
    banner.className = "consent-banner";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", "Analytics cookies");
    banner.hidden = true;
    banner.innerHTML =
      '<div class="consent-banner__inner">' +
        '<p class="consent-banner__text">I use Google Analytics to see which pages are useful to readers. ' +
        'It sets cookies only if you accept; advertising cookies stay off. ' +
        'GoatCounter, a cookieless counter, runs either way. ' +
        '<a href="/privacy/">Privacy policy</a></p>' +
        '<div class="consent-banner__actions">' +
          '<button type="button" class="consent-banner__button" data-choice="denied">Reject</button>' +
          '<button type="button" class="consent-banner__button" data-choice="granted">Accept</button>' +
        "</div>" +
      "</div>";
    banner.addEventListener("click", function (event) {
      var button = event.target.closest("[data-choice]");
      if (button) choose(button.getAttribute("data-choice"));
    });
    document.body.appendChild(banner);
  }

  function open(focus) {
    if (!banner) build();
    banner.hidden = false;
    if (focus) {
      var first = banner.querySelector("[data-choice]");
      if (first) first.focus();
    }
  }

  function close() {
    if (banner) banner.hidden = true;
  }

  // Used by window.myzharConsent.showSettings (footer button)
  window.myzharAnalyticsBanner = { open: function () { open(true); } };

  function start() {
    // Give Google's consent message time to load before deciding
    setTimeout(function () {
      googleCmpActive(function (active) {
        window.myzharGoogleCmpActive = active;
        if (active) {
          store.clear();
          return;
        }
        if (!store.read() && inEuropeTimeZone() && location.pathname.indexOf("/privacy/") !== 0) open(false);
      });
    }, 2000);
  }

  if (document.readyState === "complete") start();
  else window.addEventListener("load", start);
})();
