/* Falling snow for the winter holidays, with a round button to turn it off and on.

   - Runs only from 1 December to 6 January; outside that window this script does nothing,
     so it can stay in the site all year.
   - The snow is drawn on one fixed canvas that ignores the mouse, so links and text below it
     keep working. Flakes have different sizes and shapes (six-armed crystals and small soft
     dots), and turn slowly as they fall. Their number grows with the window size, up to a limit.
   - The button sits next to the "Back to top" button (assets/js/back-to-top.js) and is always
     visible. The reader's choice is remembered in this browser (localStorage).
   - The mouse pointer acts like wind: flakes near it are blown in the direction it moves, harder
     when it moves faster, then slowly drift back to falling. Touch screens are left out, so
     scrolling with a finger doesn't scatter the snow.
   - Readers who asked the system for reduced motion get no snow unless they turn it on.
   - The animation stops while the tab is hidden, to save battery.
   - White flakes would vanish on the light theme (assets/js/theme-toggle.js): they are blue-grey there. */
(function () {
  "use strict";

  var now = new Date();
  var month = now.getMonth();  // 0 = January
  if (!(month === 11 || (month === 0 && now.getDate() <= 6))) return;
  if (window.myzharIsBot) return;

  var STORAGE_KEY = "myzhar-snow";
  var MAX_FLAKES = 110;
  var PIXELS_PER_FLAKE = 11000;  // one flake every 11000 CSS pixels of window area

  // Wind from the pointer
  var WIND_RADIUS = 140;     // pixels around the pointer where flakes feel the wind
  var WIND_GRIP = 9;         // how quickly a flake near the pointer takes the speed of the wind (1/s)
  var WIND_SHARE = 0.7;      // the wind blows at this fraction of the pointer speed
  var WIND_DRAG = 1.2;       // how quickly a blown flake loses its extra speed (1/s)
  var MAX_PUSH = 900;        // highest extra speed of a flake, in pixels per second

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

  // Snowflake shapes, drawn once on small canvases and then copied, rotated and scaled,
  // for every flake: much cheaper than drawing each crystal line by line at every frame.
  var SPRITE = 64;  // size of each shape canvas, in pixels
  var shapes = [];
  var rgb = "";     // colour of the flakes

  function arm(c, len, branches) {
    // One arm of the crystal, pointing up from the centre, with side branches
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(0, -len);
    for (var i = 0; i < branches.length; i++) {
      var b = branches[i];  // [position along the arm, branch length]
      c.moveTo(0, -len * b[0]);
      c.lineTo(-len * b[1], -len * (b[0] + b[1]));
      c.moveTo(0, -len * b[0]);
      c.lineTo(len * b[1], -len * (b[0] + b[1]));
    }
    c.stroke();
  }

  function makeShape(drawArm, lineWidth, center) {
    var sprite = document.createElement("canvas");
    sprite.width = sprite.height = SPRITE;
    var c = sprite.getContext("2d");
    c.translate(SPRITE / 2, SPRITE / 2);
    c.strokeStyle = c.fillStyle = "rgb(" + rgb + ")";
    c.lineCap = "round";
    c.lineWidth = lineWidth;
    for (var k = 0; k < 6; k++) {
      drawArm(c);
      c.rotate(Math.PI / 3);
    }
    if (center) {
      c.beginPath();
      for (var j = 0; j < 6; j++) {
        var a = (Math.PI / 3) * j + Math.PI / 6;
        c.lineTo(Math.cos(a) * center, Math.sin(a) * center);
      }
      c.closePath();
      c.fill();
    }
    return sprite;
  }

  function makeDot() {
    var sprite = document.createElement("canvas");
    sprite.width = sprite.height = SPRITE;
    var c = sprite.getContext("2d");
    var g = c.createRadialGradient(SPRITE / 2, SPRITE / 2, 0, SPRITE / 2, SPRITE / 2, SPRITE / 2);
    g.addColorStop(0, "rgba(" + rgb + ",1)");
    g.addColorStop(0.45, "rgba(" + rgb + ",0.8)");
    g.addColorStop(1, "rgba(" + rgb + ",0)");
    c.fillStyle = g;
    c.fillRect(0, 0, SPRITE, SPRITE);
    return sprite;
  }

  var R = SPRITE / 2 - 3;  // arm length that fills the shape canvas

  function makeShapes() {
    rgb = document.documentElement.getAttribute("data-theme") === "light" ? "120,150,185" : "255,255,255";
    shapes.length = 0;
    shapes.push(makeDot());  // shape 0: soft round flake, for the smallest and farthest ones
    shapes.push(makeShape(function (c) { arm(c, R, []); }, 3.5, 4));                          // plain star
    shapes.push(makeShape(function (c) { arm(c, R, [[0.55, 0.28]]); }, 3, 0));                 // one pair of branches
    shapes.push(makeShape(function (c) { arm(c, R, [[0.35, 0.22], [0.65, 0.2]]); }, 2.6, 0)); // fern-like
    shapes.push(makeShape(function (c) { arm(c, R * 0.85, [[0.75, 0.18]]); }, 3, 9));         // plate with a hexagon centre
  }
  makeShapes();
  document.addEventListener("myzhar-theme", makeShapes);

  function newFlake(anywhere) {
    // Size: many small flakes, fewer big ones
    var size = 4 + Math.pow(Math.random(), 2.2) * 16;  // diameter in CSS pixels, 4 to 20
    var shape = size < 6 ? 0 : 1 + Math.floor(Math.random() * (shapes.length - 1));
    return {
      x: Math.random() * width,
      y: anywhere ? Math.random() * height : -size - Math.random() * 40,
      size: size,
      shape: shape,
      speed: 14 + size * 3.2 + Math.random() * 12,     // pixels per second; bigger flakes fall faster
      drift: 6 + Math.random() * 16,                   // sideways sway, in pixels
      phase: Math.random() * Math.PI * 2,
      sway: 0.4 + Math.random() * 0.8,                 // sway frequency, in radians per second
      angle: Math.random() * Math.PI,
      spin: (Math.random() - 0.5) * 1.2,               // rotation, in radians per second
      vx: 0,                                           // extra speed from the wind, in pixels per second
      vy: 0,
      alpha: shape === 0 ? 0.5 + Math.random() * 0.4 : 0.6 + Math.random() * 0.35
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

    var wanted = Math.min(MAX_FLAKES, Math.round((width * height) / PIXELS_PER_FLAKE));
    while (flakes.length < wanted) flakes.push(newFlake(true));
    flakes.length = wanted;
  }

  function draw(time) {
    if (!running) return;
    // Seconds since the previous frame, capped so a slow frame doesn't teleport the flakes
    var dt = last ? Math.min((time - last) / 1000, 0.05) : 0;
    last = time;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    // The pointer's wind fades out quickly once the pointer stops
    if (time - pointer.moved > 60) {
      var calm = Math.exp(-dt * 12);
      pointer.vx *= calm;
      pointer.vy *= calm;
    }
    var windy = pointer.active && (Math.abs(pointer.vx) + Math.abs(pointer.vy)) > 20;
    var drag = Math.exp(-dt * WIND_DRAG);

    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      var x = f.x + Math.sin(f.phase) * f.drift;

      if (windy) {
        var dx = x - pointer.x;
        var dy = f.y - pointer.y;
        var d2 = dx * dx + dy * dy;
        if (d2 < WIND_RADIUS * WIND_RADIUS) {
          // Closer to the pointer, the flake follows the wind more
          var near = 1 - Math.sqrt(d2) / WIND_RADIUS;
          var grip = Math.min(1, near * near * WIND_GRIP * dt * (8 / (4 + f.size)) * 2);
          f.vx += (pointer.vx * WIND_SHARE - f.vx) * grip;
          f.vy += (pointer.vy * WIND_SHARE - f.vy) * grip;
        }
      }
      f.vx *= drag;
      f.vy *= drag;
      var push = Math.sqrt(f.vx * f.vx + f.vy * f.vy);
      if (push > MAX_PUSH) {
        f.vx *= MAX_PUSH / push;
        f.vy *= MAX_PUSH / push;
      }

      f.x += f.vx * dt;
      f.y += (f.speed + f.vy) * dt;
      f.phase += f.sway * dt;
      f.angle += (f.spin + f.vx * 0.004) * dt;  // blown flakes spin faster

      // Blown off a side: come back from the other one
      if (f.x < -f.size * 2) f.x += width + f.size * 4;
      else if (f.x > width + f.size * 2) f.x -= width + f.size * 4;

      if (f.y - f.size > height) {
        flakes[i] = newFlake(false);
        continue;
      }
      x = f.x + Math.sin(f.phase) * f.drift;
      var scale = (f.size / SPRITE) * ratio;
      var cos = Math.cos(f.angle) * scale;
      var sin = Math.sin(f.angle) * scale;
      ctx.setTransform(cos, sin, -sin, cos, x * ratio, f.y * ratio);
      ctx.globalAlpha = f.alpha;
      ctx.drawImage(shapes[f.shape], -SPRITE / 2, -SPRITE / 2);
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
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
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

  // The pointer: position and speed, in CSS pixels and pixels per second
  var pointer = { x: 0, y: 0, vx: 0, vy: 0, t: 0, moved: 0, active: false };

  window.addEventListener("pointermove", function (e) {
    if (e.pointerType === "touch") return;
    var t = e.timeStamp || window.performance.now();
    if (pointer.active && t > pointer.t) {
      var dts = Math.max((t - pointer.t) / 1000, 0.004);
      // Smoothed, so one jumpy event doesn't make a gust
      pointer.vx = pointer.vx * 0.6 + ((e.clientX - pointer.x) / dts) * 0.4;
      pointer.vy = pointer.vy * 0.6 + ((e.clientY - pointer.y) / dts) * 0.4;
    }
    pointer.x = e.clientX;
    pointer.y = e.clientY;
    pointer.t = t;
    pointer.moved = window.performance.now();
    pointer.active = true;
  }, { passive: true });

  document.documentElement.addEventListener("pointerleave", function () {
    pointer.active = false;
    pointer.vx = pointer.vy = 0;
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
