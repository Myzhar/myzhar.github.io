/*
 * Home page banner: the circuit traces glow around the mouse pointer.
 *
 * Moves the lit circle of .home-hero::after (see "Home page banner" in assets/css/main.scss)
 * with the pointer, and fades it out when the pointer leaves the banner. Mouse only, and off
 * when the visitor asked for reduced motion.
 */
(function () {
  var hero = document.querySelector(".home-hero");
  if (!hero || !window.matchMedia) return;
  if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var frame = 0, x = 0, y = 0;

  function paint() {
    frame = 0;
    hero.style.setProperty("--glow-x", x + "px");
    hero.style.setProperty("--glow-y", y + "px");
    hero.classList.add("is-glowing");
  }

  hero.addEventListener("pointermove", function (e) {
    if (e.pointerType !== "mouse") return;
    var r = hero.getBoundingClientRect();
    x = Math.round(e.clientX - r.left);
    y = Math.round(e.clientY - r.top);
    if (!frame) frame = window.requestAnimationFrame(paint);
  });

  hero.addEventListener("pointerleave", function () {
    if (frame) { window.cancelAnimationFrame(frame); frame = 0; }
    hero.classList.remove("is-glowing");
  });
})();
