/*
 * Third-party video embeds (YouTube, Vimeo, ...).
 *
 * Embeds start as a click-to-play placeholder (thumbnail served from this site), so no
 * request reaches the provider until the visitor clicks Play. This also keeps pages fast:
 * a YouTube player is loaded only for the video that is actually watched.
 */
(function () {
  function loadEmbed(container) {
    if (container.classList.contains("video-embed--loaded")) return;

    var button = container.querySelector("[data-video-load]");
    if (!button || !button.dataset.videoSrc) return;

    var iframe = document.createElement("iframe");
    // The click already asked for the video: start playing right away
    // Keep a "#t=..." start time (Vimeo) after the query string
    var parts = button.dataset.videoSrc.split("#");
    var src = parts[0];
    var hash = parts.length > 1 ? "#" + parts.slice(1).join("#") : "";
    iframe.src = src + (src.indexOf("?") === -1 ? "?" : "&") + "autoplay=1" + hash;
    iframe.title = button.dataset.videoTitle;
    iframe.frameBorder = "0";
    iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    iframe.allowFullscreen = true;
    iframe.referrerPolicy = "strict-origin-when-cross-origin";

    container.replaceChildren(iframe);
    container.style.backgroundImage = "";
    container.classList.add("video-embed--loaded");
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-video-load]");
    if (!button) return;

    var container = button.closest("[data-video-embed]");
    if (!container) return;

    loadEmbed(container);
  });
})();
