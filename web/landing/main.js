(() => {
  "use strict";

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------------------------------
     Background video — autoplay is declared in markup; nudge it once for
     browsers that defer muted autoplay until the page is interactive.
     ---------------------------------------------------------------------- */
  const video = document.querySelector(".bg-video");
  if (video) {
    const playAttempt = video.play();
    if (playAttempt && typeof playAttempt.catch === "function") {
      playAttempt.catch(() => {});
    }
  }

  /* ------------------------------------------------------------------------
     Mobile menu
     ---------------------------------------------------------------------- */
  const burger = document.querySelector(".burger");
  const menu = document.getElementById("mobile-menu");
  const compactViewport = window.matchMedia("(max-width: 720px)");

  const menuIsOpen = () => burger?.getAttribute("aria-expanded") === "true";

  const setMenu = (open) => {
    if (!burger || !menu) return;

    if (!open && menu.hidden) {
      burger.setAttribute("aria-expanded", "false");
      document.body.classList.remove("menu-open");
      return;
    }

    const focusWasInside = menu.contains(document.activeElement);

    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    menu.hidden = !open;
    document.body.classList.toggle("menu-open", open);

    if (open) {
      const firstLink = menu.querySelector(".m-link");
      if (firstLink) {
        window.requestAnimationFrame(() => firstLink.focus({ preventScroll: true }));
      }
    } else if (focusWasInside && compactViewport.matches) {
      burger.focus({ preventScroll: true });
    }
  };

  if (burger && menu) {
    burger.addEventListener("click", () => setMenu(!menuIsOpen()));

    menu.addEventListener("click", (event) => {
      if (event.target === menu) setMenu(false);
    });

    menu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => setMenu(false));
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && menuIsOpen()) setMenu(false);
    });

    compactViewport.addEventListener("change", (event) => {
      if (!event.matches && menuIsOpen()) setMenu(false);
    });
  }

  /* ------------------------------------------------------------------------
     Stats count-up — easeOutCubic, once, when the footer is 25% visible
     ---------------------------------------------------------------------- */
  const statsRoot = document.querySelector(".stats");
  const statValues = Array.from(document.querySelectorAll(".stat-value"));

  if (!statValues.length) return;

  const formatValue = (element, value) => {
    const decimals = Number(element.dataset.decimals || "0");
    return value.toFixed(decimals) + (element.dataset.suffix || "");
  };

  const renderFinalValues = () => {
    statValues.forEach((element) => {
      element.textContent = formatValue(element, Number(element.dataset.target));
    });
  };

  const startCounters = () => {
    statValues.forEach((element, index) => {
      const target = Number(element.dataset.target);
      const duration = 1500 + index * 80;
      const startDelay = 480 + index * 90;

      window.setTimeout(() => {
        const startTime = performance.now();

        const tick = (now) => {
          const progress = Math.min(1, (now - startTime) / duration);
          const eased = 1 - Math.pow(1 - progress, 3);
          element.textContent = formatValue(element, target * eased);

          if (progress < 1) {
            window.requestAnimationFrame(tick);
          } else {
            element.textContent = formatValue(element, target);
          }
        };

        window.requestAnimationFrame(tick);
      }, startDelay);
    });
  };

  if (reduceMotion) {
    renderFinalValues();
    return;
  }

  statValues.forEach((element) => {
    element.textContent = formatValue(element, 0);
  });

  if ("IntersectionObserver" in window && statsRoot) {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          observer.disconnect();
          startCounters();
        }
      },
      { threshold: 0.25 }
    );
    observer.observe(statsRoot);
  } else {
    startCounters();
  }
})();
