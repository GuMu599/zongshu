/* Homepage video: serve the smaller loop on mobile and honor motion/data preferences. */
(function () {
  "use strict";
  if (document.body.dataset.page !== "index") return;
  const video = document.querySelector("#hero-video");
  if (!video) return;

  const mobile = window.matchMedia("(max-width: 45rem)");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  let activeSource = "";

  function stop() {
    video.pause();
    video.removeAttribute("src");
    activeSource = "";
    video.load();
  }

  function sync() {
    if (reduced.matches || (connection && connection.saveData) || document.visibilityState === "hidden") {
      stop();
      return;
    }
    const source = mobile.matches ? video.dataset.mobileSrc : video.dataset.desktopSrc;
    if (!source || source === activeSource) return;
    activeSource = source;
    video.src = source;
    video.load();
    const playback = video.play();
    if (playback && typeof playback.catch === "function") playback.catch(function () {});
  }

  mobile.addEventListener("change", sync);
  reduced.addEventListener("change", sync);
  if (connection && typeof connection.addEventListener === "function") connection.addEventListener("change", sync);
  document.addEventListener("visibilitychange", sync);
  sync();
})();
