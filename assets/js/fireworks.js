/* Fireworks in the New Year banner (_includes/masthead.html, 31 December to 14 January).

   - Draws only when the banner shows its New Year version (class holiday-banner--newyear);
     otherwise this script does nothing, so it can stay in the site all year.
   - Rockets rise from the bottom of the banner and burst into sparks that fall and fade.
     Most bursts are on the left and right sides, so the greeting in the middle stays readable.
   - The animation stops while the banner is out of view, while the tab is hidden and when the
     reader closes the banner, to save battery.
   - Readers who asked the system for reduced motion get a still picture: a few bursts, no movement. */
(function () {
  "use strict";

  if (window.myzharIsBot) return;
  var banner = document.getElementById("holiday-banner");
  if (!banner || banner.hidden || !banner.classList.contains("holiday-banner--newyear")) return;
  var canvas = banner.querySelector(".holiday-banner__fireworks");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");

  var COLORS = ["245,213,71", "255,138,61", "255,92,138", "92,200,255", "160,255,140", "255,255,255"];
  var GRAVITY = 60;          // pixels per second squared, for sparks
  var BURST_EVERY = 0.6;     // seconds between rockets, on average
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var width = 0, height = 0, ratio = 1;
  var rockets = [], sparks = [];
  var running = false, visible = true, last = 0, nextBurst = 0;

  function resize() {
    ratio = Math.min(window.devicePixelRatio || 1, 2);
    width = banner.clientWidth;
    height = banner.clientHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  function pick(list) { return list[Math.floor(Math.random() * list.length)]; }

  // A position on the sides most of the time, sometimes anywhere
  // (the text is at most 44rem wide and centred, see _sass/_mz-site.scss). On narrow screens the
  // text fills the banner, so the rockets go anywhere, less often.
  function sideX() {
    var free = Math.max(0, (width - 44 * 16) / 2);
    if (free < 80) return width * (0.05 + Math.random() * 0.9);
    var x = 12 + Math.random() * (free - 24);
    return Math.random() < 0.5 ? x : width - x;
  }

  function launch() {
    var x = sideX();
    rockets.push({
      x: x, y: height + 2,
      vx: (Math.random() - 0.5) * 20,
      vy: -(height * 1.6 + Math.random() * height * 0.8),
      top: height * (0.34 + Math.random() * 0.24),
      color: pick(COLORS)
    });
  }

  function burst(x, y, color) {
    var count = 30 + Math.floor(Math.random() * 20);
    var speed = height * (0.6 + Math.random() * 0.35);
    var second = Math.random() < 0.35 ? pick(COLORS) : color;
    for (var i = 0; i < count; i++) {
      var angle = (Math.PI * 2 * i) / count + Math.random() * 0.2;
      var v = speed * (0.55 + Math.random() * 0.45);
      sparks.push({
        x: x, y: y,
        vx: Math.cos(angle) * v,
        vy: Math.sin(angle) * v,
        life: 0,
        maxLife: 0.9 + Math.random() * 0.7,
        color: i % 3 === 0 ? second : color,
        size: 1.3 + Math.random() * 1.3
      });
    }
  }

  function step(dt) {
    var i, r, s;
    for (i = rockets.length - 1; i >= 0; i--) {
      r = rockets[i];
      r.x += r.vx * dt;
      r.y += r.vy * dt;
      if (r.y <= r.top) {
        burst(r.x, r.y, r.color);
        rockets.splice(i, 1);
      }
    }
    for (i = sparks.length - 1; i >= 0; i--) {
      s = sparks[i];
      s.life += dt;
      if (s.life >= s.maxLife) { sparks.splice(i, 1); continue; }
      s.vx *= 1 - 1.8 * dt;   // air drag
      s.vy = s.vy * (1 - 1.8 * dt) + GRAVITY * dt;
      s.x += s.vx * dt;
      s.y += s.vy * dt;
    }
  }

  function draw() {
    ctx.clearRect(0, 0, width, height);
    ctx.globalCompositeOperation = "lighter";
    var i, r, s, a;
    for (i = 0; i < rockets.length; i++) {
      r = rockets[i];
      ctx.strokeStyle = "rgba(" + r.color + ",0.8)";
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(r.x, r.y);
      ctx.lineTo(r.x - r.vx * 0.04, r.y - r.vy * 0.04);
      ctx.stroke();
    }
    for (i = 0; i < sparks.length; i++) {
      s = sparks[i];
      a = 1 - s.life / s.maxLife;
      ctx.fillStyle = "rgba(" + s.color + "," + Math.min(1, a * 1.2).toFixed(3) + ")";
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.size * (0.6 + a * 0.6), 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalCompositeOperation = "source-over";
  }

  function frame(time) {
    if (!running) return;
    var dt = last ? Math.min((time - last) / 1000, 0.05) : 0;
    last = time;
    nextBurst -= dt;
    if (nextBurst <= 0) {
      launch();
      nextBurst = BURST_EVERY * (0.5 + Math.random()) * (width < 700 ? 1.8 : 1);
    }
    step(dt);
    draw();
    window.requestAnimationFrame(frame);
  }

  function update() {
    var should = !still && visible && !banner.hidden && !document.hidden;
    if (should && !running) {
      running = true;
      last = 0;
      window.requestAnimationFrame(frame);
    } else if (!should) {
      running = false;
    }
  }

  // Reduced motion: a still picture of a few bursts, frozen while the sparks are spread out
  function drawStill() {
    sparks = [];
    var spots = [[0.07, 0.4], [0.16, 0.6], [0.84, 0.42], [0.93, 0.6]];
    for (var i = 0; i < spots.length; i++) burst(width * spots[i][0], height * spots[i][1], COLORS[i]);
    for (var t = 0; t < 0.45; t += 0.03) step(0.03);
    draw();
  }

  resize();
  if (still) {
    drawStill();
    window.addEventListener("resize", function () { resize(); drawStill(); });
    return;
  }
  window.addEventListener("resize", resize);
  document.addEventListener("visibilitychange", update);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      update();
    }).observe(banner);
  }
  // The close button hides the banner: stop drawing
  banner.querySelector(".holiday-banner__close").addEventListener("click", function () {
    running = false;
  });
  update();
})();
