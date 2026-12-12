/* Table of contents scrollspy: the theme (Minimal Mistakes) marks a section as the one being
   read only when its heading is 20 px or less from the top of the window, so a heading in
   plain sight lower down still leaves the previous section highlighted. While the reader
   scrolls, mark it as soon as it passes the middle of the window instead.

   After a jump to a heading (a click in the table of contents or a link to #section), the
   theme scrolls the heading to 20 px from the top. Keep the theme's 20 px there, until the
   reader scrolls by hand: with the middle, a short section would let the next heading, also
   above the middle, take the highlight from the one just clicked.

   The theme creates its Gumshoe scrollspy when the document is ready, after this script has
   run, so wrapping the constructor here changes only the offset and keeps the other options. */
(function () {
  "use strict";

  var ThemeGumshoe = window.Gumshoe;
  if (typeof ThemeGumshoe !== "function") return;

  var THEME_OFFSET = 20;  // px, the same as the theme's SmoothScroll offset
  var jumped = window.location.hash.length > 1;

  function offset() {
    return jumped ? THEME_OFFSET : Math.round(window.innerHeight / 2);
  }

  document.addEventListener("click", function (event) {
    var link = event.target.closest && event.target.closest('a[href^="#"]');
    if (link && link.getAttribute("href").length > 1) jumped = true;
  });

  function scrolledByHand() {
    jumped = false;
  }
  window.addEventListener("wheel", scrolledByHand, { passive: true });
  window.addEventListener("touchmove", scrolledByHand, { passive: true });
  window.addEventListener("keydown", function (event) {
    if (/^(ArrowUp|ArrowDown|PageUp|PageDown|Home|End| )$/.test(event.key)) scrolledByHand();
  });
  // Dragging the scrollbar fires no wheel or key event: a press outside the page content
  // (on the scrollbar) counts as scrolling by hand too.
  window.addEventListener("mousedown", function (event) {
    if (event.clientX >= document.documentElement.clientWidth) scrolledByHand();
  });

  function Gumshoe(selector, options) {
    var settings = Object.assign({}, options, { offset: offset });
    return new ThemeGumshoe(selector, settings);
  }
  Gumshoe.prototype = ThemeGumshoe.prototype;

  window.Gumshoe = Gumshoe;
})();
