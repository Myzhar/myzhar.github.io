/* "Back to top" button: a round button floating in the bottom right corner, shown once the
   reader has scrolled down more than one window height. A click scrolls back to the top of the
   page (smoothly, unless the reader asked the system for reduced motion). The focus is not moved
   to the top of the page: the browser would draw its focus outline around the site title.

   The button is created here, not in the page markup: without JavaScript it could not work. */
(function () {
  "use strict";

  var button = document.createElement("button");
  button.type = "button";
  button.className = "scroll-top";
  button.setAttribute("aria-label", "Back to the top of the page");
  button.title = "Back to top";
  button.innerHTML =
    '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">' +
    '<path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2.5" ' +
    'stroke-linecap="round" stroke-linejoin="round"/></svg>';
  document.body.appendChild(button);

  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var pending = false;

  function update() {
    pending = false;
    var show = window.scrollY > window.innerHeight;
    button.classList.toggle("is--visible", show);
    // Out of the Tab order while hidden
    button.tabIndex = show ? 0 : -1;
  }

  function schedule() {
    if (pending) return;
    pending = true;
    window.requestAnimationFrame(update);
  }

  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule, { passive: true });
  update();

  button.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: reducedMotion.matches ? "auto" : "smooth" });
    button.blur();
  });
})();
