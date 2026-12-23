/* Dropdowns of the header menu (markup in _includes/masthead.html).
   In the header bar they open when the mouse is over the item, or with the arrow button (touch and
   keyboard). In the hamburger menu, where the theme moves the items that do not fit, only the
   arrow button opens them, in place. Escape, or a click elsewhere, closes them. */
(function () {
  "use strict";

  var items = Array.prototype.slice.call(document.querySelectorAll(".greedy-nav .has-submenu"));
  if (!items.length) return;

  function toggleOf(item) {
    return item.querySelector(".submenu__toggle");
  }

  function isOpen(item) {
    return item.classList.contains("submenu-open");
  }

  // An open hamburger menu covers the header bar, but the keyboard still reaches the items there:
  // close it before opening their dropdown. Done with a click on its button, so the theme keeps
  // its own state right.
  function closeHamburger() {
    var links = document.querySelector(".greedy-nav .hidden-links");
    var button = document.querySelector(".greedy-nav .greedy-nav__toggle");
    if (links && button && !links.classList.contains("hidden")) button.click();
  }

  function setOpen(item, open) {
    if (open && !item.closest(".hidden-links")) closeHamburger();
    item.classList.toggle("submenu-open", open);
    toggleOf(item).setAttribute("aria-expanded", String(open));
  }

  function closeAll(except) {
    items.forEach(function (item) {
      if (item !== except) setOpen(item, false);
    });
  }

  items.forEach(function (item) {
    var openedByHover = false;
    var closeTimer;

    item.addEventListener("pointerenter", function (event) {
      if (event.pointerType !== "mouse" || item.closest(".hidden-links")) return;
      clearTimeout(closeTimer);
      if (isOpen(item)) return;
      closeAll(item);
      setOpen(item, true);
      openedByHover = true;
    });

    item.addEventListener("pointerleave", function (event) {
      if (event.pointerType !== "mouse" || item.closest(".hidden-links")) return;
      // Short delay, so a small slip of the mouse does not close the menu
      closeTimer = setTimeout(function () {
        setOpen(item, false);
      }, 200);
    });

    toggleOf(item).addEventListener("click", function (event) {
      // The theme closes the hamburger menu at any click inside it
      event.stopPropagation();
      // The mouse has just opened it on its way to the button: the click must not close it
      var open = !isOpen(item) || openedByHover;
      openedByHover = false;
      closeAll(item);
      setOpen(item, open);
    });

    // Keyboard: close when the focus moves out of the item
    item.addEventListener("focusout", function (event) {
      if (event.relatedTarget && !item.contains(event.relatedTarget)) setOpen(item, false);
    });
  });

  document.addEventListener("click", function (event) {
    if (!event.target.closest(".has-submenu")) closeAll();
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    items.filter(isOpen).forEach(function (item) {
      // Do not leave the focus on a link that is no longer visible
      if (item.querySelector(".submenu").contains(document.activeElement)) toggleOf(item).focus();
      setOpen(item, false);
    });
  });
})();
