/* Falling snow for the winter holidays, with a round button to turn it off and on.

   - Runs only from 1 December to 6 January; outside that window this script does nothing,
     so it can stay in the site all year.
   - The snow is drawn on one fixed canvas that ignores the mouse, so links and text below it
     keep working. The number of flakes grows with the window size, up to a limit.
   - The button sits next to the "Back to top" button (assets/js/back-to-top.js) and is always
     visible. The reader's choice is remembered in this browser (localStorage).
   - Readers who asked the system for reduced motion get no snow unless they turn it on.
   - The animation stops while the tab is hidden, to save battery. */
(function () {
  "use strict";

  var now = new Date();
  var month = now.getMonth();  // 0 = January
  if (!(month === 11 || (month === 0 && now.getDate() <= 6))) return;
  if (window.myzharIsBot) return;

  var STORAGE_KEY = "myzhar-snow";
  var MAX_FLAKES = 140;
  var PIXELS_PER_FLAKE = 9000;  // one flake every 9000 CSS pixels of window area

  function savedChoice() {
    try {
      return window.localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      return null;
    }
  }

  function saveChoice(on) {
    try {
      window.localStorage.setItem(STORAGE_KEY, on ? "on" : "off");
    } catch (e) {
      // Storage blocked: the choice lasts until the page is left
    }
  }

  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var choice = savedChoice();
  var enabled = choice ? choice === "on" : !reducedMotion;

  // The canvas
  var canvas = document.createElement("canvas");
  canvas.className = "snow-canvas";
  canvas.setAttribute("aria-hidden", "true");
  var ctx = canvas.getContext("2d");
  if (!ctx) return;

  // The button
  var button = document.createElement("button");
  button.type = "button";
  button.className = "snow-toggle";
  button.innerHTML =
    '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">' +
    '<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">' +
    '<path d="M12 2v20M3.3 7l17.4 10M3.3 17l17.4-10"/>' +
    '<path d="M9.5 3.5 12 6l2.5-2.5M9.5 20.5 12 18l2.5 2.5"/>' +
    '<path d="M4 10.5l3.4-.9-.9-3.4M20 13.5l-3.4.9.9 3.4"/>' +
    '<path d="M4 13.5l3.4.9-.9 3.4M20 10.5l-3.4-.9.9-3.4"/>' +
    '</g><path class="snow-toggle__slash" d="M4 4l16 16" fill="none" stroke="currentColor" ' +
    'stroke-width="2.5" stroke-linecap="round"/></svg>';

  var flakes = [];
  var width = 0;
  var height = 0;
  var ratio = 1;
  var running = false;
  var frame = 0;
  var last = 0;

  function newFlake(anywhere) {
    var r = 1 + Math.random() * 2.6;  // radius in CSS pixels
    return {
      x: Math.random() * width,
      y: anywhere ? Math.random() * height : -r - Math.random() * 40,
      r: r,
      speed: 18 + r * 14 + Math.random() * 12,  // pixels per second; bigger flakes fall faster
      drift: 6 + Math.random() * 14,            // sideways sway, in pixels
      phase: Math.random() * Math.PI * 2,
      sway: 0.4 + Math.random() * 0.8,          // sway frequency, in radians per second
      alpha: 0.45 + Math.random() * 0.45
    };
  }

  function resize() {
    width = window.innerWidth;
    height = window.innerHeight;
    ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    canvas.style.width = width + "px";
    canvas.style.height = height + "px";
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

    var wanted = Math.min(MAX_FLAKES, Math.round((width * height) / PIXELS_PER_FLAKE));
    while (flakes.length < wanted) flakes.push(newFlake(true));
    flakes.length = wanted;
  }

  function draw(time) {
    if (!running) return;
    // Seconds since the previous frame, capped so a slow frame doesn't teleport the flakes
    var dt = last ? Math.min((time - last) / 1000, 0.05) : 0;
    last = time;

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = "#fff";
    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      f.y += f.speed * dt;
      f.phase += f.sway * dt;
      var x = f.x + Math.sin(f.phase) * f.drift;
      if (f.y - f.r > height) {
        flakes[i] = newFlake(false);
        continue;
      }
      ctx.globalAlpha = f.alpha;
      ctx.beginPath();
      ctx.arc(x, f.y, f.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    frame = window.requestAnimationFrame(draw);
  }

  function start() {
    if (running || !enabled || document.hidden) return;
    running = true;
    last = 0;
    canvas.classList.add("is--visible");
    frame = window.requestAnimationFrame(draw);
  }

  function stop(clear) {
    running = false;
    window.cancelAnimationFrame(frame);
    if (clear) {
      canvas.classList.remove("is--visible");
      ctx.clearRect(0, 0, width, height);
    }
  }

  function updateButton() {
    button.setAttribute("aria-pressed", enabled ? "true" : "false");
    button.setAttribute("aria-label", "Falling snow");
    button.title = enabled ? "Turn the snow off" : "Turn the snow on";
  }

  button.addEventListener("click", function () {
    enabled = !enabled;
    saveChoice(enabled);
    updateButton();
    if (enabled) {
      start();
    } else {
      stop(true);
    }
    button.blur();
  });

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      stop(false);
    } else {
      start();
    }
  });

  var resizePending = false;
  window.addEventListener("resize", function () {
    if (resizePending) return;
    resizePending = true;
    window.requestAnimationFrame(function () {
      resizePending = false;
      resize();
    });
  }, { passive: true });

  document.body.appendChild(canvas);
  document.body.appendChild(button);
  resize();
  updateButton();
  start();
})();
