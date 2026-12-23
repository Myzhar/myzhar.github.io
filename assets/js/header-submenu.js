/* Dropdowns of the header menu (markup in _includes/masthead.html).
   In the header bar they open when the mouse is over the item, or with the arrow button (touch and
   keyboard). In the hamburger menu, where the theme moves the items that do not fit, only the
   arrow button opens them, in place. Escape closes the last level opened, a click elsewhere
   closes everything. The items of a dropdown can have a dropdown of their own (second level). */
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

  function inBar(item) {
    return !item.closest(".hidden-links");
  }

  function isNested(item) {
    return !!item.parentNode.closest(".has-submenu");
  }

  // The second level opens on the right of the first one, or on the left if there is more room
  function placeBeside(item) {
    var panel = item.parentNode.getBoundingClientRect();
    var pageWidth = document.documentElement.clientWidth;
    var right = pageWidth - panel.right;
    var wanted = 26 * parseFloat(getComputedStyle(document.documentElement).fontSize);
    var left = right < wanted && panel.left > right;
    item.classList.toggle("submenu--left", left);
    item.style.setProperty("--submenu-room", Math.floor((left ? panel.left : right) - 8) + "px");
  }

  function setOpen(item, open) {
    if (open && inBar(item)) {
      closeHamburger();
      if (isNested(item)) placeBeside(item);
    }
    // A closed item does not keep its second level open
    if (!open) items.forEach(function (other) {
      if (other !== item && item.contains(other) && isOpen(other)) setOpen(other, false);
    });
    item.classList.toggle("submenu-open", open);
    toggleOf(item).setAttribute("aria-expanded", String(open));
  }

  // Closes everything but the given item and the one it is in
  function closeAll(except) {
    items.forEach(function (item) {
      if (!except || !item.contains(except)) setOpen(item, false);
    });
  }

  items.forEach(function (item) {
    var openedByHover = false;
    var openTimer;
    var closeTimer;

    function openByHover() {
      closeAll(item);
      setOpen(item, true);
      openedByHover = true;
    }

    item.addEventListener("pointerenter", function (event) {
      if (event.pointerType !== "mouse" || !inBar(item)) return;
      clearTimeout(closeTimer);
      if (isOpen(item)) return;
      // The mouse can cross other rows on its way to an open second level: wait before switching
      var siblingOpen = isNested(item) && item.parentNode.querySelector(".submenu-open");
      if (siblingOpen) openTimer = setTimeout(openByHover, 150);
      else openByHover();
    });

    item.addEventListener("pointerleave", function (event) {
      if (event.pointerType !== "mouse" || !inBar(item)) return;
      clearTimeout(openTimer);
      // Short delay, so a small slip of the mouse does not close the menu
      closeTimer = setTimeout(function () {
        setOpen(item, false);
      }, 200);
    });

    toggleOf(item).addEventListener("click", function (event) {
      // The theme closes the hamburger menu at any click inside it
      event.stopPropagation();
      clearTimeout(openTimer);
      clearTimeout(closeTimer);
      // The mouse has just opened it on its way to the button: the click must not close it
      var open = !isOpen(item) || openedByHover;
      openedByHover = false;
      // In the hamburger menu the others stay open: closing a long list above would move the page
      if (inBar(item)) closeAll(item);
      setOpen(item, open);
    });

    // Keyboard: close when the focus moves out of the item. Not in the hamburger menu: a tap on
    // another item moves the focus first, and closing a list above would move that item away
    // from the finger before the click
    item.addEventListener("focusout", function (event) {
      if (!inBar(item)) return;
      if (event.relatedTarget && !item.contains(event.relatedTarget)) setOpen(item, false);
    });
  });

  document.addEventListener("click", function (event) {
    if (!event.target.closest(".has-submenu")) closeAll();
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    // The last one in page order is the deepest
    var item = items.filter(isOpen).pop();
    if (!item) return;
    // Do not leave the focus on a link that is no longer visible
    if (item.querySelector(".submenu").contains(document.activeElement)) toggleOf(item).focus();
    setOpen(item, false);
  });
})();
