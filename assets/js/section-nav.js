/* Section menu in the sidebar (_includes/sidebar-custom.html): in a long section the current page can
   be below the visible part of the sidebar. Scroll the sidebar, never the page, to bring it to the
   middle. If it is already in sight nothing moves. */
(function () {
  "use strict";

  var sidebar = document.querySelector(".sidebar.sticky");
  var active = sidebar && sidebar.querySelector(".section-nav a.active");
  if (!active) return;

  function reveal() {
    if (sidebar.scrollHeight <= sidebar.clientHeight) return;  // it all fits, or narrow screen
    var box = sidebar.getBoundingClientRect();
    var item = active.getBoundingClientRect();
    if (item.top >= box.top && item.bottom <= box.bottom) return;
    sidebar.scrollTop += item.top - box.top - (sidebar.clientHeight - item.height) / 2;
  }

  reveal();
})();
