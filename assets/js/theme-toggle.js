/* Light / dark button in the header (_includes/masthead.html).

   - The site is dark by default; the light theme is for readers who find a dark page hard to read.
   - It is a second stylesheet (assets/css/light.scss) loaded after the default one. A reader who
     already chose it gets it from the script in _includes/head.html, before the page is drawn.
   - The choice is remembered in this browser (localStorage key myzhar-theme).
   - On phones, the bar of the browser takes the colour of the header (theme-color).
   - Scripts that draw with their own colours listen to the "myzhar-theme" event (assets/js/snow.js). */
(function () {
  "use strict";

  var STORAGE_KEY = "myzhar-theme";
  var root = document.documentElement;
  var button = document.querySelector(".theme-toggle");
  if (!button || !window.myzharLightCss) return;

  function isLight() {
    return root.getAttribute("data-theme") === "light";
  }

  function save(light) {
    try {
      if (light) window.localStorage.setItem(STORAGE_KEY, "light");
      else window.localStorage.removeItem(STORAGE_KEY);
    } catch (e) {
      // Storage blocked: the choice lasts until the page is left
    }
  }

  function update() {
    var meta = document.querySelector('meta[name="theme-color"]');
    var header = document.querySelector(".masthead");
    if (meta && header) meta.content = window.getComputedStyle(header).backgroundColor;
    button.setAttribute("aria-pressed", isLight() ? "true" : "false");
    button.title = isLight() ? "Switch to the dark theme" : "Switch to the light theme";
  }

  function apply(light) {
    if (light) root.setAttribute("data-theme", "light");
    else root.removeAttribute("data-theme");
    update();
    document.dispatchEvent(new Event("myzhar-theme"));
  }

  function setTheme(light) {
    var link = document.getElementById("light-theme");
    if (!light) {
      if (link) link.parentNode.removeChild(link);
      apply(false);
      return;
    }
    if (link) return;  // already on, or still loading
    link = document.createElement("link");
    link.rel = "stylesheet";
    link.id = "light-theme";
    link.href = window.myzharLightCss;
    link.onload = function () { if (link.parentNode) apply(true); };
    link.onerror = function () {
      // Not downloaded: stay dark
      if (link.parentNode) link.parentNode.removeChild(link);
      save(false);
    };
    // Right after the default stylesheet, where head.html puts it too
    var main = document.querySelector('link[rel="stylesheet"][href*="/assets/css/main.css"]');
    if (main) main.parentNode.insertBefore(link, main.nextSibling);
    else document.head.appendChild(link);
  }

  button.addEventListener("click", function () {
    var light = !document.getElementById("light-theme");
    save(light);
    setTheme(light);
  });

  // Changed in another tab
  window.addEventListener("storage", function (e) {
    if (e.key === STORAGE_KEY) setTheme(e.newValue === "light");
  });

  update();
})();
