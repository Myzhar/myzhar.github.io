/*
 * Home page banner: carousel with the newest posts, one at a time, in a loop.
 *
 * Moves to the next post every data-interval seconds (home_hero.latest_posts.interval in
 * index.md); the dots go to a post, the arrows to the previous and next one. It waits while the mouse is over it, while it has the
 * keyboard focus and while it is out of view; the button stops it until pressed again, and
 * so does a touch. No automatic movement and no slide effect when the visitor asked for
 * reduced motion. Markup: _includes/home-hero.html.
 */
(function () {
  var box = document.querySelector(".home-hero__posts");
  if (!box || !window.matchMedia || !window.IntersectionObserver) return;

  var track = box.querySelector(".home-hero__posts-track");
  var slides = [].slice.call(track.children);
  var dots = [].slice.call(box.querySelectorAll(".home-hero__posts-dot"));
  var button = box.querySelector(".home-hero__posts-toggle");
  var prev = box.querySelector(".home-hero__posts-arrow--prev");
  var next = box.querySelector(".home-hero__posts-arrow--next");
  var count = slides.length;
  if (count < 2) return;

  // Never shorter than the slide effect (0.35 s)
  var interval = Math.max(500, (parseFloat(box.getAttribute("data-interval")) || 5) * 1000);
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  var current = 0, timer = 0;
  var paused = false, hovered = false, visible = false;

  // A copy of the first post after the last one: the loop goes on in the same direction
  var copy = slides[0].cloneNode(true);
  copy.setAttribute("aria-hidden", "true");
  copy.inert = true;
  track.appendChild(copy);

  function place(position, animate) {
    track.classList.toggle("is-moving", animate && !reduced.matches);
    track.style.transform = "translateX(" + -100 * position + "%)";
  }

  // From the copy back to the real first post, unseen
  function rewind() {
    place(0, false);
    track.getBoundingClientRect();  // applies the jump before the next slide effect
  }

  function show(index, position) {
    current = index;
    slides.forEach(function (slide, i) { slide.inert = i !== index; });
    dots.forEach(function (dot, i) {
      if (i === index) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
    place(position, true);
  }

  var onCopy = false;
  function go(index, forward) {
    if (onCopy) { rewind(); onCopy = false; }
    onCopy = !!forward && index === 0 && !reduced.matches;
    show(index, onCopy ? count : index);
  }

  function goNext() { go((current + 1) % count, true); }

  function goPrev() {
    if (current > 0 || reduced.matches) { go((current + count - 1) % count); return; }
    // From the first post to the last one: start from the copy, to slide by one post only
    place(count, false);
    track.getBoundingClientRect();
    onCopy = false;
    show(count - 1, count - 1);
  }

  track.addEventListener("transitionend", function (e) {
    if (e.target === track && onCopy) { rewind(); onCopy = false; }
  });

  function schedule() {
    window.clearInterval(timer);
    timer = window.setInterval(function () {
      if (paused || hovered || !visible || document.hidden || reduced.matches) return;
      if (box.querySelector(":focus-visible")) return;
      goNext();
    }, interval);
  }

  function setPaused(value) {
    paused = value;
    var label = paused ? "Play" : "Pause";
    button.classList.toggle("is-paused", paused);
    button.setAttribute("aria-label", label);
    button.title = label;
    schedule();
  }

  function showButton() { button.hidden = reduced.matches; }

  dots.forEach(function (dot, i) {
    dot.addEventListener("click", function () { go(i); schedule(); });
  });
  prev.addEventListener("click", function () { goPrev(); schedule(); });
  next.addEventListener("click", function () { goNext(); schedule(); });
  button.addEventListener("click", function () { setPaused(!paused); });
  box.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "touch" && !button.contains(e.target)) setPaused(true);
  });
  box.addEventListener("pointerenter", function (e) { hovered = e.pointerType === "mouse"; });
  box.addEventListener("pointerleave", function () { hovered = false; schedule(); });
  if (reduced.addEventListener) reduced.addEventListener("change", showButton);

  new IntersectionObserver(function (entries) {
    visible = entries[entries.length - 1].isIntersecting;
    // Every teaser is about to be shown: load them all (never happens on phones)
    if (visible) box.querySelectorAll("img").forEach(function (img) { img.loading = "eager"; });
  }).observe(box);

  box.classList.add("is-ready");
  box.querySelector(".home-hero__posts-nav").hidden = false;
  prev.hidden = next.hidden = false;
  showButton();
  show(0, 0);
  schedule();
})();
