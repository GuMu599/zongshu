/* Play the homepage video once and honor motion/data preferences. */
(function () {
  "use strict";
  if (document.body.dataset.page !== "index") return;
  const video = document.querySelector("#hero-video");
  if (!video) return;

  const mobile = window.matchMedia("(max-width: 45rem)");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  let finished = false;

  function stop() {
    if (!video.hasAttribute("src")) return;
    video.pause();
    video.removeAttribute("src");
    video.load();
  }

  function sync() {
    if (reduced.matches || (connection && connection.saveData)) {
      stop();
      return;
    }
    if (finished) return;
    if (document.visibilityState === "hidden") {
      video.pause();
      return;
    }
    if (!video.hasAttribute("src")) {
      video.src = mobile.matches ? video.dataset.mobileSrc : video.dataset.desktopSrc;
    }
    const playback = video.play();
    if (playback && typeof playback.catch === "function") playback.catch(function () {});
  }

  video.addEventListener("ended", () => { finished = true; });
  reduced.addEventListener("change", sync);
  if (connection && typeof connection.addEventListener === "function") connection.addEventListener("change", sync);
  document.addEventListener("visibilitychange", sync);
  sync();
})();
