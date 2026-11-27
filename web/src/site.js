/* 综枢 · 站点脚本（三页共用：首页 / 使用 / 产出） */
(function () {
  "use strict";

  const PAGE = document.body.dataset.page || "index";
  const q = (sel) => document.querySelector(sel);
  const qa = (sel) => Array.prototype.slice.call(document.querySelectorAll(sel));
  const remPixels = (value) => value * parseFloat(getComputedStyle(document.documentElement).fontSize);

  function esc(v) {
    return String(v === null || v === undefined ? "" : v)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function clip(value, n) {
    const t = String(value || "");
    return t.length > n ? t.slice(0, n - 1) + "…" : t;
  }

  function textOf(id) {
    const node = document.getElementById(id);
    if (!node) return null;
    const hex = node.textContent.replace(/\s+/g, "");
    if (!hex || hex.length % 2) return null;
    const bytes = new Uint8Array(hex.length / 2);
    for (let i = 0; i < bytes.length; i += 1) {
      bytes[i] = parseInt(hex.substr(i * 2, 2), 16);
    }
    return new TextDecoder("utf-8").decode(bytes);
  }

  function jsonOf(id) {
    const raw = textOf(id);
    if (raw === null) return null;
    try {
      return JSON.parse(raw);
    } catch (err) {
      return null;
    }
  }

  function validServiceUrl(value) {
    try {
      const url = new URL(value);
      return url.protocol === "https:" ||
        (url.protocol === "http:" && (url.hostname === "localhost" || url.hostname === "127.0.0.1"));
    } catch (_error) {
      return false;
    }
  }

  function addMarkdown(parent, value) {
    const node = document.createElement("div");
    node.className = "markdown-body";
    node.innerHTML = DOMPurify.sanitize(marked.parse(String(value || ""), { gfm: true }), {
      ALLOWED_TAGS: ["p", "br", "strong", "em", "del", "h1", "h2", "h3", "h4", "h5", "h6",
        "ul", "ol", "li", "blockquote", "pre", "code", "hr", "a", "table", "thead", "tbody", "tr", "th", "td"],
      ALLOWED_ATTR: ["href", "title", "start", "align"],
    });
    node.querySelectorAll("a").forEach((link) => {
      const href = link.getAttribute("href") || "";
      if (!/^(https?:|mailto:|#)/i.test(href)) link.removeAttribute("href");
      if (/^https?:/i.test(href)) {
        link.target = "_blank";
        link.rel = "noopener noreferrer";
      }
    });
    parent.appendChild(node);
    return node;
  }

  function sayFallback() {
    const node = q("#fallback");
    if (node) node.hidden = false;
  }

  /* ---------------------------------------------------------------- 顶栏 */
  function bootNav() {
    const top = q(".top");
    if (!top) return;
    const setVar = () => document.documentElement.style.setProperty("--nav-h", top.offsetHeight + "px");
    const paperbar = PAGE === "read" ? q("#paperbar") : null;
    const topIn = top.querySelector(".top-in");
    const nav = topIn && topIn.querySelector(".nav");
    const paperSlot = paperbar ? document.createElement("div") : null;
    if (paperSlot) paperSlot.className = "paperbar-slot";
    let paperInIsland = false;
    const movingControls = paperbar && topIn && nav ? [
      topIn.querySelector(".brand"), nav,
      paperbar.querySelector(".pb-heading"), paperbar.querySelector(".pb-actions"),
    ].filter(Boolean) : [];
    const controlAnimations = new Map();
    const animateControlsMove = (positions) => {
      if (!positions) return;
      controlAnimations.forEach((animation) => animation.cancel());
      controlAnimations.clear();
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      positions.forEach((from, element) => {
        const to = element.getBoundingClientRect();
        const dx = from.left - to.left;
        const dy = from.top - to.top;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
        // Match the existing .top-in contraction; its width keeps moving both sides.
        const animation = element.animate([
          { transform: "translate3d(" + dx + "px," + dy + "px,0)" },
          { transform: "translate3d(0,0,0)" },
        ], { duration: 550, easing: "cubic-bezier(.22,.8,.24,1)" });
        controlAnimations.set(element, animation);
        animation.onfinish = () => controlAnimations.delete(element);
      });
    };
    const onScroll = () => {
      const island = window.scrollY > remPixels(2.5);
      const positions = paperbar && island !== paperInIsland ?
        new Map(movingControls.map((element) => [element, element.getBoundingClientRect()])) : null;
      top.classList.toggle("island", island);
      if (paperbar && topIn && nav && paperSlot) {
        if (island && !paperInIsland) {
          paperSlot.style.height = paperbar.offsetHeight + "px";
          paperbar.parentNode.insertBefore(paperSlot, paperbar);
          topIn.insertBefore(paperbar, nav);
          topIn.classList.add("read-paper-island");
          paperbar.classList.add("in-island");
          paperInIsland = true;
          setVar();
        } else if (!island && paperInIsland) {
          paperSlot.parentNode.insertBefore(paperbar, paperSlot);
          paperSlot.remove();
          topIn.classList.remove("read-paper-island");
          paperbar.classList.remove("in-island");
          paperInIsland = false;
          setVar();
        }
        paperbar.classList.toggle("on", island);
        animateControlsMove(positions);
      }
    };
    setVar();
    window.addEventListener("resize", setVar);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* 写作侧栏与阅读抽屉共用同一份论文目录；只保存题目、页面地址和归档状态。 */
  const PAPERS_KEY = "zongshu.papers";
  const DEFAULT_PAPERS = [{ id: "gut", title: "肠道菌群与抑郁 · 证据版图", href: "read.html" }];
  let paperLibrary = DEFAULT_PAPERS;

  function loadPapers() {
    try {
      const raw = localStorage.getItem(PAPERS_KEY);
      if (raw === null) paperLibrary = DEFAULT_PAPERS;
      else {
        const stored = JSON.parse(raw);
        if (Array.isArray(stored)) paperLibrary = stored;
      }
    } catch (_error) { /* 浏览器禁用存储时，本页仍可使用目录。 */ }
    return paperLibrary.filter((paper) => {
      if (!paper || typeof paper.id !== "string" || typeof paper.title !== "string" || !paper.title.trim()
          || typeof paper.href !== "string") return false;
      try {
        const url = new URL(paper.href, location.href);
        return url.origin === location.origin && /^(https?:|file:)$/.test(url.protocol);
      } catch (_error) { return false; }
    });
  }

  function archivePaper(id, archived) {
    paperLibrary = loadPapers().map((paper) => paper.id === id ? { ...paper, archived } : paper);
    try { localStorage.setItem(PAPERS_KEY, JSON.stringify(paperLibrary)); } catch (_error) { /* 仅内存保存 */ }
  }

  function isCurrentPaper(paper) {
    const url = new URL(paper.href, location.href);
    return url.pathname === location.pathname && url.search === location.search;
  }

  function bootPaperPicker() {
    const button = q("#paper-switch");
    const drawer = q("#paper-picker");
    const list = q("#paper-picker-list");
    const notice = q("#paper-switch-notice");
    if (!button || !drawer || !list || !notice) return;
    let noticeTimer;

    function close(restoreFocus) {
      drawer.hidden = true;
      button.setAttribute("aria-expanded", "false");
      if (restoreFocus) button.focus({ preventScroll: true });
    }

    function open() {
      const papers = loadPapers().filter((paper) => !paper.archived);
      clearTimeout(noticeTimer);
      notice.hidden = true;
      if (!papers.some((paper) => !isCurrentPaper(paper))) {
        close(false);
        notice.textContent = "暂无可切换论文，请前往写作页面进行编写。";
        notice.hidden = false;
        noticeTimer = setTimeout(() => { notice.hidden = true; }, 5000);
        return;
      }
      list.replaceChildren();
      papers.forEach((paper) => {
        const row = document.createElement("li");
        const link = document.createElement("a");
        link.href = paper.href;
        link.title = paper.title;
        const title = document.createElement("span");
        title.textContent = paper.title;
        link.appendChild(title);
        if (isCurrentPaper(paper)) {
          link.setAttribute("aria-current", "page");
          link.insertAdjacentHTML("beforeend", '<svg viewBox="0 0 20 20" width="1rem" height="1rem" aria-hidden="true"><path d="m4 10 4 4 8-8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>');
          link.addEventListener("click", (event) => { event.preventDefault(); close(true); });
        }
        row.appendChild(link);
        list.appendChild(row);
      });
      drawer.hidden = false;
      list.scrollTop = 0;
      button.setAttribute("aria-expanded", "true");
      list.querySelector("a").focus({ preventScroll: true });
      if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        drawer.animate([{ opacity: 0, transform: "translate(-50%, calc(-50% - .5rem))" }, { opacity: 1, transform: "translate(-50%, -50%)" }],
          { duration: 200, easing: "ease-out" });
      }
    }

    button.addEventListener("click", () => drawer.hidden ? open() : close(true));
    q("#paper-picker-close").addEventListener("click", () => close(true));
    document.addEventListener("click", (event) => {
      if (!drawer.hidden && !drawer.contains(event.target) && !button.contains(event.target)) close(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") { close(!drawer.hidden); notice.hidden = true; }
    });
    window.addEventListener("storage", (event) => {
      if (event.key === PAPERS_KEY || event.key === null) {
        if (!drawer.hidden) open();
      }
    });
  }

  /* ================================================================ 使用页 */
  const RUN = (PAGE === "use") ? jsonOf("pkg-run") : null;
  let SESSION_CONFIG = null;

  function openModal(id) {
    const m = q("#" + id);
    if (!m) return;
    m.hidden = false;
    document.body.classList.add("modal-open");
    const field = m.querySelector(".modal-scroll input, .fld input");
    if (field) field.focus();
  }

  function closeModal(id) {
    const m = q("#" + id);
    if (!m) return;
    m.hidden = true;
    if (id === "edit-modal") {
      cancelAIRewrite();
      EDIT = null;
    }
    if (!qa(".modal").some((modal) => !modal.hidden)) document.body.classList.remove("modal-open");
  }

  function bootUse() {
    const ds = q(".ds");
    const sideToggle = q("#side-toggle");
    const side = q("#side");

    function setSide(collapsed) {
      if (!ds) return;
      ds.classList.toggle("collapsed", collapsed);
      if (side) side.inert = collapsed;
      if (sideToggle) {
        sideToggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
        const label = collapsed ? "展开侧边栏" : "收起侧边栏";
        sideToggle.setAttribute("aria-label", label);
        sideToggle.title = label;
      }
    }

    if (sideToggle) sideToggle.addEventListener("click", () => setSide(!ds.classList.contains("collapsed")));

    /* 我的综述：悬停出垃圾桶，删掉进垃圾桶，可还原 */
    const history = q("#history");
    const trash = q("#trash");
    const trashBlock = q("#trash-block");

    function renderHistory() {
      if (!history || !trash) return;
      const selected = history.querySelector("li.on");
      const selectedId = selected ? selected.dataset.id : "gut";
      history.replaceChildren();
      trash.replaceChildren();
      loadPapers().forEach((paper) => {
        const li = document.createElement("li");
        li.dataset.id = paper.id;
        li.classList.toggle("on", paper.id === selectedId && !paper.archived);
        const title = document.createElement("span");
        title.className = "ds-item-t";
        title.textContent = paper.title;
        li.appendChild(title);
        const btn = document.createElement("button");
        btn.className = "ds-trash";
        btn.type = "button";
        btn.setAttribute("aria-label", paper.archived ? "还原这篇综述" : "归档这篇综述");
        btn.title = paper.archived ? "还原" : "归档";
        btn.innerHTML = '<svg viewBox="0 0 24 24" width="0.9375rem" height="0.9375rem" aria-hidden="true"><path fill="currentColor" d="M9 3h6l1 2h4v2H4V5h4l1-2Zm-3 6h12l-1 12H7L6 9Zm4 2v8h1.5v-8H10Zm3.5 0v8H15v-8h-1.5Z"/></svg>';
        btn.addEventListener("click", (event) => {
          event.stopPropagation();
          archivePaper(paper.id, !paper.archived);
          renderHistory();
        });
        li.appendChild(btn);
        (paper.archived ? trash : history).appendChild(li);
      });
      if (!history.children.length) {
        const empty = document.createElement("li");
        empty.className = "empty";
        empty.textContent = "还没有别的综述";
        history.appendChild(empty);
      }
      if (trashBlock) trashBlock.hidden = !trash.children.length;
    }
    renderHistory();
    window.addEventListener("storage", (event) => {
      if (event.key === PAPERS_KEY || event.key === null) renderHistory();
    });

    /* 设置入口：统一打开完整设置页；兼容带具体分区的数据入口 */
    const sections = { lib: "#set-lib", ai: "#set-ai" };
    qa("[data-settings]").forEach((btn) => {
      btn.addEventListener("click", () => {
        openModal("lib-modal");
        const target = q(sections[btn.dataset.settings]);
        if (target) {
          setTimeout(() => target.scrollIntoView({ block: "start", behavior: "smooth" }), 80);
        }
      });
    });

    const libState = q("#lib-state");
    const libSave = q("#lib-save");
    const libSkip = q("#lib-skip");
    const libHelp = q("#lib-help");
    const libClose = q("#lib-close");

    function val(sel) {
      const el = q(sel);
      return el ? String(el.value || "") : "";
    }

    const modelInput = q("#aimodel");
    const modelSelect = q("#aimodel-select");
    const modelLabel = q("#aimodel-label");
    const detectModels = q("#detect-models");
    const modelState = q("#model-state");
    let modelRequest = 0;
    let modelController = null;

    function showManualModel() {
      modelInput.hidden = false;
      modelSelect.hidden = true;
      modelLabel.htmlFor = "aimodel";
    }

    function invalidateModels() {
      modelRequest += 1;
      if (modelController) modelController.abort();
      showManualModel();
      modelState.hidden = true;
      detectModels.disabled = false;
      detectModels.removeAttribute("aria-busy");
    }

    ["#aikey", "#aiurl"].forEach((selector) => {
      q(selector).addEventListener("input", invalidateModels);
    });
    modelSelect.addEventListener("change", () => {
      modelInput.value = modelSelect.value;
      libCheck();
      modelSelect.scrollIntoView({ block: "nearest" });
    });
    detectModels.addEventListener("click", async () => {
      const key = val("#aikey").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiKey);
      const url = val("#aiurl").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiUrl);
      modelState.hidden = false;
      modelState.dataset.error = "true";
      if (!key || !validServiceUrl(url || "")) {
        modelState.textContent = "请先填写 AI 服务商 API key 和有效的 baseURL。";
        return;
      }
      const request = ++modelRequest;
      if (modelController) modelController.abort();
      const controller = new AbortController();
      modelController = controller;
      detectModels.disabled = true;
      detectModels.setAttribute("aria-busy", "true");
      modelState.dataset.error = "false";
      modelState.textContent = "正在检测模型名称…";
      try {
        const response = await fetch("/api/models", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ai_key: key, ai_url: url }),
          signal: AbortSignal.any([controller.signal, AbortSignal.timeout(50000)]),
        });
        if (request !== modelRequest) return;
        if ((response.headers.get("Content-Type") || "").indexOf("application/json") < 0) {
          throw new Error("模型检测服务未就绪，请重启本机服务后重试。");
        }
        const payload = await response.json();
        if (request !== modelRequest) return;
        if (!response.ok) throw new Error(payload.error || "模型检测失败，可继续手动填写模型名称。");
        const models = payload.models;
        if (!Array.isArray(models) || !models.length || models.some((id) => typeof id !== "string" || !id.trim())) {
          throw new Error("未检测到可用模型，可继续手动填写模型名称。");
        }
        const current = modelInput.value.trim();
        const choices = current && !models.includes(current) ? [current].concat(models) : models;
        modelSelect.replaceChildren();
        choices.forEach((id) => {
          const option = document.createElement("option");
          option.value = id;
          option.textContent = id;
          modelSelect.appendChild(option);
        });
        modelSelect.value = current || models[0];
        modelInput.value = modelSelect.value;
        modelInput.hidden = true;
        modelSelect.hidden = false;
        modelLabel.htmlFor = "aimodel-select";
        modelState.textContent = "检测到 " + models.length + " 个模型";
        modelSelect.dispatchEvent(new Event("change"));
      } catch (error) {
        if (request !== modelRequest) return;
        showManualModel();
        modelState.dataset.error = "true";
        modelState.textContent = error.name === "TimeoutError" ? "模型检测超时，可重试或手动填写名称。"
          : (error.message || "模型检测失败，可继续手动填写模型名称。");
      } finally {
        if (request === modelRequest) {
          detectModels.disabled = false;
          detectModels.removeAttribute("aria-busy");
          modelController = null;
        }
      }
    });

    function libCheck() {
      const bad = [];
      const openalexKey = val("#apikey").trim() || (SESSION_CONFIG && SESSION_CONFIG.openalexKey);
      const openalexUrl = val("#apiurl").trim() || (SESSION_CONFIG && SESSION_CONFIG.openalexUrl);
      const aiKey = val("#aikey").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiKey);
      const aiUrl = val("#aiurl").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiUrl);
      const model = val("#aimodel").trim() || (SESSION_CONFIG && SESSION_CONFIG.model);
      if (!openalexKey) bad.push("文献库 API key 还没填写");
      if (!validServiceUrl(openalexUrl || "")) bad.push("文献库地址必须使用 HTTPS（本机测试地址除外）");
      if (!aiKey) bad.push("AI 服务商 API key 还没填写");
      if (!validServiceUrl(aiUrl || "")) bad.push("AI 服务商地址必须使用 HTTPS（本机测试地址除外）");
      if (!model) bad.push("AI 模型名称还没填写");
      if (libState) libState.textContent = bad.join("；") + (bad.length ? "。" : "");
      return bad.length === 0;
    }

    ["#apikey", "#apiurl", "#aikey", "#aiurl", "#aimodel"].forEach((sel) => {
      const el = q(sel);
      if (el) el.addEventListener("input", () => {
        libCheck();
        (el.hidden ? modelSelect : el).scrollIntoView({ block: "nearest" });
      });
    });

    if (libSave) {
      libSave.addEventListener("click", () => {
        if (!libCheck()) return;
        SESSION_CONFIG = {
          openalexKey: val("#apikey").trim() || (SESSION_CONFIG && SESSION_CONFIG.openalexKey),
          openalexUrl: val("#apiurl").trim() || (SESSION_CONFIG && SESSION_CONFIG.openalexUrl) || "https://api.openalex.org",
          mailto: val("#mailto").trim() || (SESSION_CONFIG && SESSION_CONFIG.mailto) || "",
          aiKey: val("#aikey").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiKey),
          aiUrl: val("#aiurl").trim() || (SESSION_CONFIG && SESSION_CONFIG.aiUrl),
          model: val("#aimodel").trim() || (SESSION_CONFIG && SESSION_CONFIG.model),
        };
        q("#apikey").value = "";
        q("#aikey").value = "";
        ds.dataset.library = "on";
        closeModal("lib-modal");
        if (!tourSeen) setTimeout(showTour, 260);
      });
    }
    if (libSkip) libSkip.addEventListener("click", () => closeModal("lib-modal"));
    if (libClose) libClose.addEventListener("click", () => closeModal("lib-modal"));
    if (libHelp) libHelp.addEventListener("click", () => openModal("tut-modal"));
    const tutClose = q("#tut-close");
    if (tutClose) tutClose.addEventListener("click", () => closeModal("tut-modal"));

    qa(".modal").forEach((m) => {
      m.addEventListener("click", (e) => {
        if (e.target === m) closeModal(m.id);
      });
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") qa(".modal").forEach((m) => { if (!m.hidden) closeModal(m.id); });
    });

    const TOUR_KEY = "zongshu.tour.v1";
    const TOUR_STEPS = [
      { target: "#new-chat", step: "1-2", title: "新建文章", body: "在左上角新建一篇综述。" },
      { target: "#ask", step: "2-2", title: "开始对话", body: "在底部输入方向并发送。" },
    ];
    let tourSeen = false;
    try { tourSeen = localStorage.getItem(TOUR_KEY) === "1"; } catch (_error) {}
    let tourEl = null;
    let tourSpot = null;
    let tourCard = null;
    let tourIndex = 0;
    let tourOpen = false;

    function markTourSeen() {
      tourSeen = true;
      try { localStorage.setItem(TOUR_KEY, "1"); } catch (_error) {}
    }

    function placeTour() {
      if (!tourOpen || !tourEl || !tourCard || !tourSpot) return;
      const target = q(TOUR_STEPS[tourIndex].target);
      const edge = 16;
      const gap = 14;
      if (!target) {
        tourSpot.hidden = true;
        tourCard.style.left = Math.max(edge, (innerWidth - tourCard.offsetWidth) / 2) + "px";
        tourCard.style.top = Math.max(edge, (innerHeight - tourCard.offsetHeight) / 2) + "px";
        return;
      }
      const rect = target.getBoundingClientRect();
      const pad = 6;
      tourSpot.hidden = false;
      tourSpot.style.left = rect.left - pad + "px";
      tourSpot.style.top = rect.top - pad + "px";
      tourSpot.style.width = rect.width + pad * 2 + "px";
      tourSpot.style.height = rect.height + pad * 2 + "px";
      const w = tourCard.offsetWidth;
      const h = tourCard.offsetHeight;
      let left;
      let top;
      if (tourIndex === 0) {
        left = rect.right + gap;
        top = rect.top + (rect.height - h) / 2;
        if (left + w > innerWidth - edge) {
          if (rect.left - gap - w >= edge) {
            left = rect.left - gap - w;
          } else {
            left = rect.left;
            top = rect.bottom + gap;
            if (top + h > innerHeight - edge) top = rect.top - h - gap;
          }
        }
      } else {
        left = rect.left + (rect.width - w) / 2;
        top = rect.top - h - gap;
        if (top < edge) top = rect.bottom + gap;
      }
      left = Math.min(Math.max(left, edge), innerWidth - w - edge);
      top = Math.min(Math.max(top, edge), innerHeight - h - edge);
      tourCard.style.left = left + "px";
      tourCard.style.top = top + "px";
    }

    function renderTourStep() {
      const step = TOUR_STEPS[tourIndex];
      tourEl.querySelector("#tour-step").textContent = step.step;
      tourEl.querySelector("#tour-title").textContent = step.title;
      tourEl.querySelector("#tour-body").textContent = step.body;
      const next = tourEl.querySelector("#tour-next");
      next.textContent = tourIndex === TOUR_STEPS.length - 1 ? "完成" : "下一步";
      placeTour();
      next.focus({ preventScroll: true });
    }

    function closeTour() {
      if (!tourOpen) return;
      tourOpen = false;
      tourEl.hidden = true;
      document.body.classList.remove("tour-open");
      markTourSeen();
      const target = q(TOUR_STEPS[tourIndex].target);
      if (target) target.focus({ preventScroll: true });
    }

    function buildTour() {
      if (tourEl) return;
      tourEl = document.createElement("div");
      tourEl.className = "tour";
      tourEl.hidden = true;
      tourEl.innerHTML = '<div class="tour-spot" aria-hidden="true"></div>'
        + '<section class="tour-card" role="dialog" aria-modal="true" aria-labelledby="tour-title" aria-describedby="tour-body">'
        + '<p class="tour-step" id="tour-step"></p>'
        + '<h2 id="tour-title"></h2>'
        + '<p id="tour-body"></p>'
        + '<div class="tour-actions"><button class="tour-skip" id="tour-skip" type="button">跳过</button>'
        + '<button class="btn tour-next" id="tour-next" type="button">下一步</button></div>'
        + "</section>";
      document.body.appendChild(tourEl);
      tourSpot = tourEl.querySelector(".tour-spot");
      tourCard = tourEl.querySelector(".tour-card");
      tourEl.querySelector("#tour-skip").addEventListener("click", closeTour);
      tourEl.querySelector("#tour-next").addEventListener("click", () => {
        if (tourIndex === TOUR_STEPS.length - 1) {
          closeTour();
          return;
        }
        tourIndex += 1;
        renderTourStep();
      });
      tourEl.addEventListener("keydown", (e) => {
        if (e.key !== "Tab") return;
        const skip = tourEl.querySelector("#tour-skip");
        const next = tourEl.querySelector("#tour-next");
        if (e.shiftKey && document.activeElement === skip) {
          e.preventDefault();
          next.focus();
        } else if (!e.shiftKey && document.activeElement === next) {
          e.preventDefault();
          skip.focus();
        }
      });
      document.addEventListener("keydown", (e) => {
        if (!tourOpen || e.key !== "Escape") return;
        e.preventDefault();
        closeTour();
      });
      window.addEventListener("resize", placeTour);
      window.addEventListener("scroll", placeTour, true);
    }

    function showTour() {
      if (tourSeen || tourOpen) return;
      if (ds && ds.classList.contains("collapsed")) setSide(false);
      buildTour();
      tourIndex = 0;
      tourOpen = true;
      tourEl.hidden = false;
      document.body.classList.add("tour-open");
      renderTourStep();
      requestAnimationFrame(placeTour);
    }

    const newChat = q("#new-chat");
    const chat = q("#chat");
    const cancelTaskButton = q("#cancel-task");

    function bubble(role, html) {
      return '<div class="msg ' + role + '">' + html + "</div>";
    }

    function renderGreeting() {
      if (!chat) return;
      chat.innerHTML = "";
      chat.insertAdjacentHTML("beforeend", bubble("bot",
        '<p class="say"><b>固定演示案例 · ' + esc((RUN && RUN.theme) || "示例主题") + "</b></p>"
        + "<p>以下六步来自已完成的演示任务，只用于展示流程，不是你当前输入的结果。</p>"));
      chat.insertAdjacentHTML("beforeend", bubble("me", "<p>演示输入：" + esc((RUN && RUN.theme) || "示例主题") + "</p>"));
      ((RUN && RUN.steps) || []).forEach((st, i) => {
        chat.insertAdjacentHTML("beforeend", bubble("bot",
          '<p class="say st"><b>' + (i + 1) + "　" + esc(st.title) + "</b></p>"
          + "<p>" + esc(st.body) + "</p>"
          + (st.fact ? '<p class="fact">' + esc(st.fact) + "</p>" : "")));
      });
      chat.insertAdjacentHTML("beforeend", bubble("bot",
        '<a class="demo-result" href="read.html">查看演示案例成稿<span aria-hidden="true">↗</span></a>'));
    }

    function renderNewChat() {
      if (!chat || taskRunning) return;
      chat.innerHTML = "";
      chat.insertAdjacentHTML("beforeend", bubble("bot",
        '<p class="say">新任务已准备好。输入一个具体研究方向，提交后将按实际检索和模型返回结果展示过程。</p>'
        + '<p class="fact">未配置文献库 key 与 AI 模型时不会启动任务。</p>'));
      if (ask) ask.focus();
    }

    if (newChat) newChat.addEventListener("click", renderNewChat);

    const searchOpen = q("#search-open");
    const searchInput = q("#chat-search");
    const searchResults = q("#search-results");

    function renderSearchResults() {
      if (!searchResults) return;
      const query = (searchInput && searchInput.value || "").trim().toLocaleLowerCase();
      const matches = qa("#history li[data-id]").filter((item) => {
        const title = (item.querySelector(".ds-item-t") || item).textContent.trim().toLocaleLowerCase();
        return !query || title.includes(query);
      });
      searchResults.replaceChildren();
      if (!matches.length) {
        const empty = document.createElement("p");
        empty.className = "ds-search-empty";
        empty.textContent = "没有找到匹配的综述";
        searchResults.appendChild(empty);
        return;
      }
      matches.forEach((item) => {
        const result = document.createElement("button");
        result.type = "button";
        result.className = "ds-search-result";
        result.setAttribute("role", "option");
        result.textContent = (item.querySelector(".ds-item-t") || item).textContent.trim();
        result.addEventListener("click", () => {
          qa("#history li[data-id]").forEach((entry) => entry.classList.remove("on"));
          item.classList.add("on");
          closeModal("search-modal");
          setSide(false);
          if (chat && !chat.children.length) renderGreeting();
        });
        searchResults.appendChild(result);
      });
    }

    if (searchOpen) {
      searchOpen.addEventListener("click", () => {
        if (searchInput) searchInput.value = "";
        renderSearchResults();
        openModal("search-modal");
        if (searchInput) searchInput.focus();
      });
    }
    if (searchInput) searchInput.addEventListener("input", renderSearchResults);
    const searchClose = q("#search-close");
    if (searchClose) searchClose.addEventListener("click", () => closeModal("search-modal"));

    const ask = q("#ask");
    const run = q("#run");
    let askWidth = 0;

    function autosize() {
      if (!ask) return;
      ask.style.height = "auto";
      ask.style.height = Math.min(ask.scrollHeight, parseFloat(getComputedStyle(ask).maxHeight)) + "px";
    }

    function addMessage(role) {
      const node = document.createElement("div");
      node.className = "msg " + role;
      chat.appendChild(node);
      return node;
    }

    function addText(parent, tag, value, className) {
      const node = document.createElement(tag || "p");
      if (className) node.className = className;
      node.textContent = String(value || "");
      parent.appendChild(node);
      return node;
    }

    function setTaskStage(node, event) {
      const list = node.querySelector(".run-list");
      let row = Array.from(list.children).find((item) => item.dataset.step === event.id);
      if (!row) {
        row = document.createElement("li");
        row.dataset.step = event.id;
        list.appendChild(row);
      }
      row.dataset.state = event.status;
      row.replaceChildren();
      const heading = addText(row, "div", "", "run-heading");
      addText(heading, "span", "", "run-icon").setAttribute("aria-hidden", "true");
      addText(heading, "strong", event.title);
      addText(heading, "span", event.status === "done" ? "已完成" : event.status === "error" ? "未完成" : "进行中", "run-state");
      if (event.detail) addText(row, "p", event.detail, "run-detail");
      node.querySelector("summary").textContent = "正在处理 · " + event.title;
      chat.scrollTop = chat.scrollHeight;
    }

    function finishProgress(node, failed) {
      const running = node.querySelector('li[data-state="running"]');
      if (running && failed) {
        running.dataset.state = "error";
        running.querySelector(".run-state").textContent = "未完成";
      }
      node.querySelector("summary").textContent = failed ? "任务已停止 · 查看过程" : "处理已完成 · 查看过程";
      node.open = !!failed;
    }

    function renderAnalysis(parent, result, works, queryInfo) {
      const known = new Map(works.map((work) => [work.id, work]));
      addText(parent, "p", "本次实际检索：英文「" + queryInfo.english + "」与中文「" + queryInfo.chinese
        + "」；合并重复记录后有 " + result.search_count + " 篇含摘要条目，其中 " + result.analysis_count
        + " 篇参与分析，引用 " + works.length + " 篇。OpenAlex 搜索预计费用约 $0.002。", "fact");
      addMarkdown(parent, result.summary);
      const used = new Set();
      (Array.isArray(result.findings) ? result.findings : []).forEach((finding) => {
        if (!finding || typeof finding.text !== "string") return;
        const cited = (Array.isArray(finding.work_ids) ? finding.work_ids : []).filter((id) => known.has(id));
        if (!cited.length) return;
        const row = addMarkdown(parent, finding.text);
        const citations = document.createElement("div");
        citations.className = "finding-sources";
        cited.forEach((id) => {
          used.add(id);
          const work = known.get(id);
          const link = document.createElement("a");
          link.href = id;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          link.textContent = "[" + work.year + "，" + clip(work.title, 64) + "]";
          citations.appendChild(link);
        });
        row.appendChild(citations);
      });
      if (!used.size) throw new Error("模型没有引用本次检索到的论文；任务已停止，不展示无来源结论。");
      if (result.limitations) addMarkdown(parent, "阅读边界：" + result.limitations).classList.add("fact");
      addText(parent, "p", "当前结果仅依据公开题录与摘要；未获取或核验全文，不是可直接投稿的完整综述。", "fact");
      const refs = document.createElement("div");
      refs.className = "result-refs";
      addText(refs, "p", "本次引用的论文");
      works.filter((work) => used.has(work.id)).forEach((work) => {
        const link = document.createElement("a");
        link.href = work.id;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = (work.authors.join("、") || "作者信息缺失") + "（" + work.year + "）· " + work.title;
        refs.appendChild(link);
      });
      parent.appendChild(refs);
    }

    let taskRunning = false;
    let activeTaskId = "";
    let taskController = null;
    let cancelRequested = false;

    async function cancelEndpoint(taskId) {
      if (!taskId) return Promise.resolve();
      const response = await fetch("/api/cancel", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ task_id: taskId }),
        keepalive: true,
        signal: AbortSignal.timeout(5000),
      });
      if (!response.ok) throw new Error("取消请求未被服务接受，请重试。");
    }

    if (cancelTaskButton) {
      cancelTaskButton.addEventListener("click", async () => {
        if (!activeTaskId || !taskController || cancelRequested) return;
        cancelTaskButton.disabled = true;
        cancelTaskButton.textContent = "正在停止…";
        const controller = taskController;
        try {
          await cancelEndpoint(activeTaskId);
          if (taskController !== controller) return;
          cancelRequested = true;
          controller.abort();
        } catch (_error) {
          if (taskController !== controller) return;
          cancelTaskButton.disabled = false;
          cancelTaskButton.textContent = "取消失败，点击重试";
        }
      });
    }
    window.addEventListener("pagehide", () => {
      if (activeTaskId) void cancelEndpoint(activeTaskId).catch(() => {});
    });

    async function send() {
      if (!chat || taskRunning) return;
      const text = (ask && ask.value || "").trim();
      if (!text) return;
      chat.insertAdjacentHTML("beforeend", bubble("me", "<p>" + esc(text) + "</p>"));
      if (ask) { ask.value = ""; autosize(); }
      chat.scrollTop = chat.scrollHeight;

      if (!SESSION_CONFIG || !SESSION_CONFIG.openalexKey || !SESSION_CONFIG.aiKey || !SESSION_CONFIG.model) {
        const help = addMessage("bot");
        addText(help, "p", "本次任务尚未运行：先配置文献库 API key、AI 服务商 API key 和模型名称，再重新发送。固定演示案例不会被当作本次输入的结果。", "say");
        const configure = document.createElement("button");
        configure.type = "button";
        configure.className = "ds-config-cta";
        configure.textContent = "打开设置";
        configure.addEventListener("click", () => openModal("lib-modal"));
        help.appendChild(configure);
        chat.scrollTop = chat.scrollHeight;
        return;
      }

      taskRunning = true;
      activeTaskId = crypto.randomUUID();
      taskController = new AbortController();
      cancelRequested = false;
      if (run) run.disabled = true;
      if (newChat) newChat.disabled = true;
      if (cancelTaskButton) {
        cancelTaskButton.hidden = false;
        cancelTaskButton.disabled = true;
        cancelTaskButton.textContent = "正在启动…";
      }
      const output = addMessage("bot");
      const progress = document.createElement("details");
      progress.className = "run-steps";
      progress.open = true;
      addText(progress, "summary", "运行过程");
      addText(progress, "ol", "", "run-list");
      output.appendChild(progress);
      try {
        progress.querySelector("summary").textContent = "正在连接任务服务…";
        const response = await fetch("/api/research", {
          method: "POST",
          headers: { "Content-Type": "application/json", "Accept": "application/x-ndjson" },
          body: JSON.stringify({
            topic: text,
            config: {
              openalex_key: SESSION_CONFIG.openalexKey,
              openalex_url: SESSION_CONFIG.openalexUrl,
              mailto: SESSION_CONFIG.mailto,
              ai_key: SESSION_CONFIG.aiKey,
              ai_url: SESSION_CONFIG.aiUrl,
              model: SESSION_CONFIG.model,
            },
            task_id: activeTaskId,
          }),
          signal: AbortSignal.any([taskController.signal, AbortSignal.timeout(420000)]),
        });
        if (!response.ok || !response.body) throw new Error("本机任务服务未就绪，请重启综枢服务后重试。");
        if (cancelTaskButton) {
          cancelTaskButton.disabled = false;
          cancelTaskButton.textContent = "取消任务";
        }
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let pending = "";
        let result = null;
        while (true) {
          const chunk = await reader.read();
          pending += decoder.decode(chunk.value || new Uint8Array(), { stream: !chunk.done });
          const lines = pending.split("\n");
          pending = lines.pop() || "";
          for (const line of lines) {
            if (!line.trim()) continue;
            const event = JSON.parse(line);
            if (event.type === "stage") setTaskStage(progress, event);
            else if (event.type === "result") result = event.result;
            else if (event.type === "error") throw new Error(event.message || "任务失败。");
          }
          if (chunk.done) break;
        }
        if (pending.trim()) {
          const event = JSON.parse(pending);
          if (event.type === "result") result = event.result;
          else if (event.type === "error") throw new Error(event.message || "任务失败。");
        }
        if (!result) throw new Error("任务服务未返回最终结果；任务已停止。");
        addText(output, "p", "本次检索与分析已完成", "say st");
        renderAnalysis(output, result, result.works || [], result.query || { english: "", chinese: "" });
        finishProgress(progress, false);
      } catch (error) {
        void cancelEndpoint(activeTaskId).catch(() => {});
        finishProgress(progress, true);
        addText(output, "p", cancelRequested ? "已请求停止任务；当前正在等待中的服务请求结束后，不会继续后续步骤。" : "本次任务已停止，没有使用固定案例替代。", "say st");
        if (!cancelRequested) addText(output, "p", error && error.message ? error.message : "请求失败。请检查设置、网络或服务商兼容性后重试。", "fact");
      } finally {
        taskRunning = false;
        activeTaskId = "";
        taskController = null;
        cancelRequested = false;
        if (run) run.disabled = false;
        if (newChat) newChat.disabled = false;
        if (cancelTaskButton) {
          cancelTaskButton.hidden = true;
          cancelTaskButton.disabled = false;
          cancelTaskButton.textContent = "取消任务";
        }
        chat.scrollTop = chat.scrollHeight;
      }
    }

    if (run) run.addEventListener("click", send);
    if (ask) {
      ask.addEventListener("input", autosize);
      ask.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          send();
        }
      });
      autosize();
      const composer = q(".ds-box");
      if (composer && "ResizeObserver" in window) {
        new ResizeObserver((entries) => {
          const width = Math.round(entries[0].contentRect.width);
          if (!width || width === askWidth) return;
          askWidth = width;
          autosize();
        }).observe(composer);
      }
      window.addEventListener("resize", autosize);
    }

    renderGreeting();
    if (location.hash === "#tutorial") openModal("tut-modal");
    else openModal("lib-modal");
  }

  /* ================================================================ 产出页 */
  const READ = {};

  async function readInit() {
    READ.draft = jsonOf("pkg-draft");
    READ.frags = jsonOf("pkg-anchors") || [];
    READ.article = textOf("pkg-article");
    if (!READ.draft || !READ.frags.length) return false;
    READ.byId = new Map();
    READ.frags.forEach((f) => READ.byId.set(f.id, f));
    READ.rows = [];
    let n = 0;
    (READ.draft.sections || []).forEach((sec) => {
      (sec.sentences || []).forEach((s) => {
        n += 1;
        READ.rows.push({ n: n, s: s, sec: sec });
      });
    });
    READ.edits = [];
    const routeKey = location.pathname + location.search;
    const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(READ.article));
    const version = Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
    READ.lsKey = "zongshu.read.edits." + encodeURIComponent(routeKey) + "." + version;
    READ.storageNotice = "";
    const validEdits = (edits) => {
      if (!Array.isArray(edits)) return false;
      const seen = new Set();
      return edits.every((edit) => {
        if (!edit || !Number.isInteger(edit.n) || seen.has(edit.n)) return false;
        seen.add(edit.n);
        const row = READ.rows.find((item) => item.n === edit.n);
        return row && typeof edit.from === "string" && edit.from.length > 0
          && row.s.s.includes(edit.from) && typeof edit.to === "string"
          && (edit.batch === undefined || typeof edit.batch === "string")
          && (edit.sourceRows === undefined || (Array.isArray(edit.sourceRows)
            && edit.sourceRows.length > 0 && edit.sourceRows.every((n) => Number.isInteger(n)
              && READ.rows.some((item) => item.n === n))));
      });
    };
    try {
      const raw = localStorage.getItem(READ.lsKey);
      let saved = raw ? JSON.parse(raw) : null;
      if (!saved) saved = JSON.parse(localStorage.getItem("zongshu.read.edits." + encodeURIComponent(routeKey)) || "null");
      // Migrate only the old default-paper record when its stored article matches exactly.
      if (!saved && location.pathname.endsWith("/read.html") && !location.search) {
        const legacy = JSON.parse(localStorage.getItem("zongshu.read.edits.history") || "null");
        const oldEdits = JSON.parse(localStorage.getItem("zongshu.read.edits") || "null");
        if (legacy && legacy.article === READ.article && Array.isArray(oldEdits)
            && JSON.stringify(legacy.current) === JSON.stringify(oldEdits)) {
          saved = { article: legacy.article, edits: oldEdits, undo: legacy.undo, redo: legacy.redo };
        }
      }
      if (saved && saved.article === READ.article && validEdits(saved.edits)) {
        READ.edits = saved.edits;
        READ.undo = Array.isArray(saved.undo) && saved.undo.every(validEdits)
          ? saved.undo : (READ.edits.length ? [[]] : []);
        READ.redo = Array.isArray(saved.redo) && saved.redo.every(validEdits) ? saved.redo : [];
        if (!Array.isArray(saved.undo) || !saved.undo.every(validEdits)
            || !Array.isArray(saved.redo) || !saved.redo.every(validEdits)) {
          READ.storageNotice = "部分修改历史无效，已保留有效正文；旧存储记录仍保留。";
        }
      } else {
        READ.undo = [];
        READ.redo = [];
        if (saved) READ.storageNotice = "本地修改与当前文章不匹配或记录损坏，未应用；旧存储记录仍保留。";
      }
    } catch (_error) {
      READ.edits = [];
      READ.undo = [];
      READ.redo = [];
      READ.storageNotice = "无法读取本地修改，已显示原文；请检查浏览器存储设置，旧记录未删除。";
    }
    READ.articleRanges = new Map();
    let offset = 0;
    let sectionRows = [];
    marked.lexer(READ.article || "").forEach((token) => {
      if (token.type === "heading") {
        sectionRows = READ.rows.filter((row) => row.sec.title === token.text.trim());
      } else if (token.type === "paragraph") {
        let cursor = 0;
        sectionRows.forEach((row) => {
          if (READ.articleRanges.has(row.n)) return;
          const start = token.raw.indexOf(row.s.s, cursor);
          if (start < 0) return;
          READ.articleRanges.set(row.n, { start: offset + start, end: offset + start + row.s.s.length });
          cursor = start + row.s.s.length;
        });
      }
      offset += token.raw.length;
    });
    return true;
  }

  function idsOf(sent) {
    return (sent.anchors || []).map((a) => (typeof a === "string" ? a : a && a.id)).filter(Boolean);
  }

  function sourceIdsOfRow(row) {
    const edit = READ.edits.find((entry) => entry.n === row.n && Array.isArray(entry.sourceRows));
    const rows = edit ? READ.rows.filter((source) => edit.sourceRows.includes(source.n)) : [row];
    return Array.from(new Set(rows.flatMap((source) => idsOf(source.s))));
  }

  function strength(ids) {
    if (!ids.length) return "none";
    const tiers = ids.map((i) => (READ.byId.get(i) || {}).tier);
    return tiers.every((t) => t === "abstract") ? "weak" : "full";
  }

  function saveEdits(edits, undo, redo) {
    try {
      localStorage.setItem(READ.lsKey, JSON.stringify({
        article: READ.article, edits, undo, redo,
      }));
      return true;
    } catch (_error) {
      return false;
    }
  }

  function restoreEdit(direction) {
    const source = direction === "undo" ? READ.undo : READ.redo;
    const target = direction === "undo" ? READ.redo : READ.undo;
    if (!source.length) return;
    const nextEdits = source[source.length - 1];
    const nextSource = source.slice(0, -1);
    const nextTarget = target.concat([JSON.parse(JSON.stringify(READ.edits))]);
    const nextUndo = direction === "undo" ? nextSource : nextTarget;
    const nextRedo = direction === "undo" ? nextTarget : nextSource;
    if (!saveEdits(nextEdits, nextUndo, nextRedo)) {
      q("#edit-state").textContent = "无法保存撤销/重做状态；当前内容未改变，请检查浏览器存储空间。";
      return;
    }
    READ.edits = nextEdits;
    READ.undo = nextUndo;
    READ.redo = nextRedo;
    buildPaper();
    updateBar();
    q("#selection-edit").hidden = true;
    q("#edit-state").textContent = direction === "undo" ? "已撤销修改" : "已重做修改";
  }

  function editedParts(n, base) {
    const segs = [{ t: base, c: false }];
    let applied = 0;
    READ.edits.forEach((e) => {
      if (e.n !== n) return;
      for (let i = 0; i < segs.length; i += 1) {
        if (segs[i].c) continue;
        const k = segs[i].t.indexOf(e.from);
        if (k < 0) continue;
        if (e.from === base && segs.length === 1) {
          let start = 0;
          let end = 0;
          while (start < base.length && start < e.to.length && base[start] === e.to[start]) start += 1;
          while (end < base.length - start && end < e.to.length - start &&
            base[base.length - end - 1] === e.to[e.to.length - end - 1]) end += 1;
          segs.splice(0, 1,
            { t: e.to.slice(0, start), c: false },
            { t: e.to.slice(start, e.to.length - end), c: true },
            { t: end ? e.to.slice(-end) : "", c: false });
          applied += 1;
          break;
        }
        const cut = [];
        if (k) cut.push({ t: segs[i].t.slice(0, k), c: false });
        if (e.to) cut.push({ t: e.to, c: true });
        const rest = segs[i].t.slice(k + e.from.length);
        if (rest) cut.push({ t: rest, c: false });
        segs.splice(i, 1, ...cut);
        applied += 1;
        break;
      }
    });
    return { segs, applied };
  }

  function chapterOf(secTitle) {
    const t = String(secTitle || "");
    if (/^\s*\d{1,2}[.．]\d{1,2}/.test(t)) return t.replace(/^\s*(\d{1,2})[.．].*$/, "$1");
    return null;
  }

  function buildToc() {
    const toc = q("#toc");
    const body = q("#body");
    if (!toc || !body) return;
    toc.innerHTML = "";
    const groups = [];
    let currentGroup = null;
    READ.draft.sections.forEach((sec) => {
      const item = { sec, title: sec.title || "", children: [] };
      const isSub = /^\s*\d{1,2}[.．]\d{1,2}/.test(item.title);
      if (isSub && currentGroup) currentGroup.children.push(item);
      else {
        groups.push(item);
        currentGroup = isSub ? null : item;
      }
    });
    const makeLink = (item, isSub) => {
      const a = document.createElement("a");
      a.href = "#sec-" + item.sec.id;
      a.className = isSub ? "sub" : "";
      a.textContent = item.title;
      a.addEventListener("click", () => {
        document.body.classList.remove("toc-open");
        const t = q("#toc-toggle");
        if (t) t.setAttribute("aria-expanded", "false");
      });
      return a;
    };
    groups.forEach((item) => {
      const group = document.createElement("div");
      group.className = "toc-group";
      const row = document.createElement("div");
      row.className = "toc-row";
      row.appendChild(makeLink(item, false));
      if (item.children.length) {
        const toggle = document.createElement("button");
        toggle.type = "button";
        toggle.className = "toc-toggle";
        toggle.setAttribute("aria-expanded", "true");
        toggle.setAttribute("aria-label", "收起下级目录：" + item.title);
        toggle.title = "收起下级目录";
        toggle.innerHTML = '<svg viewBox="0 0 16 16" width="0.875rem" height="0.875rem" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
        const children = document.createElement("div");
        children.className = "toc-children";
        item.children.forEach((child) => children.appendChild(makeLink(child, true)));
        toggle.addEventListener("click", () => {
          const expanded = toggle.getAttribute("aria-expanded") === "true";
          toggle.setAttribute("aria-expanded", expanded ? "false" : "true");
          toggle.setAttribute("aria-label", (expanded ? "展开下级目录：" : "收起下级目录：") + item.title);
          toggle.title = expanded ? "展开下级目录" : "收起下级目录";
          children.hidden = expanded;
        });
        row.appendChild(toggle);
        group.appendChild(row);
        group.appendChild(children);
      } else {
        group.appendChild(row);
      }
      toc.appendChild(group);
    });
  }

  function buildPaper() {
    const host = q("#body");
    if (!host) return;
    host.innerHTML = "";
    const h1 = document.createElement("h1");
    h1.textContent = READ.draft.title || "";
    host.appendChild(h1);

    const contentBySection = new Map();
    let currentTop = null;
    READ.draft.sections.forEach((sec) => {
      const title = sec.title || "";
      const isSub = /^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      if (!isSub) currentTop = null;
      const level = isSub ? 3 : 2;
      const section = document.createElement("section");
      section.className = "read-section level-" + level;
      const h = document.createElement(isSub ? "h3" : "h2");
      h.id = "sec-" + sec.id;
      const titleText = document.createElement("span");
      titleText.textContent = title;
      h.appendChild(titleText);
      const content = document.createElement("div");
      content.className = "read-section-content";
      contentBySection.set(sec.id, content);
      section.appendChild(h);
      section.appendChild(content);
      if (!isSub) {
        const rule = document.createElement("div");
        rule.className = "sec-rule";
        content.appendChild(rule);
        currentTop = section;
      }
      const parent = isSub && currentTop ? currentTop.querySelector(":scope > .read-section-content") : host;
      parent.appendChild(section);

      const rows = READ.rows.filter((r) => r.sec === sec);
      if (rows.length) {
        const p = document.createElement("p");
        p.className = "para";
        rows.forEach((r, idx) => {
          const ids = sourceIdsOfRow(r);
          const st = strength(ids);
          const ed = editedParts(r.n, r.s.s || "");
          if (!ed.segs.some((segment) => segment.t)) return;
          const span = document.createElement("span");
          span.className = "sent" + (ids.length ? " has-ev" : "") + (st === "weak" ? " weak" : "")
            + (st === "none" ? " narr" : "") + (ed.applied ? " edited" : "");
          span.id = "sent-" + r.n;
          span.dataset.n = r.n;
          ed.segs.forEach((sg) => {
            if (sg.c) {
              const m = document.createElement("mark");
              m.className = "did";
              m.textContent = sg.t;
              span.appendChild(m);
            } else {
              span.appendChild(document.createTextNode(sg.t));
            }
          });
          p.appendChild(span);
          if (st === "weak") {
            const sup = document.createElement("sup");
            sup.className = "mk weak";
            sup.textContent = "摘要";
            p.appendChild(sup);
          } else if (st === "none") {
            const sup = document.createElement("sup");
            sup.className = "mk narr";
            sup.textContent = "AI 归纳";
            p.appendChild(sup);
          }
          if (idx < rows.length - 1) p.appendChild(document.createTextNode(" "));
        });
        content.appendChild(p);
      }
    });

    // Keep the editable, evidence-marked sentences from draft.json, and restore
    // non-sentence article blocks (currently tables) from the canonical Markdown.
    let activeSectionId = null;
    let tableIndex = 0;
    let previousToken = null;
    marked.lexer(READ.article || "").forEach((token) => {
      if (token.type === "heading") {
        const section = (READ.draft.sections || []).find((item) => item.title === token.text.trim());
        activeSectionId = section ? section.id : null;
        previousToken = token;
        return;
      }
      if (token.type !== "table" || !activeSectionId) {
        if (token.type !== "space") previousToken = token;
        return;
      }
      const content = contentBySection.get(activeSectionId);
      if (!content) return;
      const rendered = document.createElement("div");
      rendered.className = "markdown-body article-table";
      rendered.dataset.articleTable = String(++tableIndex);
      rendered.innerHTML = DOMPurify.sanitize(marked.parse(token.raw), {
        ALLOWED_TAGS: ["table", "thead", "tbody", "tr", "th", "td"],
        ALLOWED_ATTR: ["align"],
      });
      const nextSection = content.querySelector(":scope > .read-section");
      if (previousToken && previousToken.type === "paragraph" && /^\s*(?:表\s*\d|Table\s+\d)/i.test(previousToken.text)
          && !READ.rows.some((row) => row.sec.id === activeSectionId && previousToken.text.includes(row.s.s))) {
        const caption = document.createElement("p");
        caption.className = "article-table-caption";
        caption.textContent = previousToken.text;
        content.insertBefore(caption, nextSection);
      }
      content.insertBefore(rendered, nextSection);
      previousToken = token;
    });
  }

  function buildRefs() {
    const host = q("#refs-body");
    if (!host) return;
    const groups = [];
    const idToGroup = new Map();
    const numToId = new Map();

    READ.draft.sections.forEach((sec) => {
      const title = sec.title || "";
      const isTop = !/^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      if (!isTop) return;
      const m = title.match(/^\s*(\d{1,2})/);
      if (m) numToId.set(m[1], sec.id);
      idToGroup.set(sec.id, groups.length);
      groups.push({ title: title, works: [], seen: new Set() });
    });

    READ.draft.sections.forEach((sec) => {
      const title = sec.title || "";
      const isTop = !/^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      let gid = idToGroup.get(sec.id);
      if (gid === undefined) {
        const m = title.match(/^\s*(\d{1,2})[.．]/);
        const topId = m ? numToId.get(m[1]) : null;
        gid = topId ? idToGroup.get(topId) : undefined;
      }
      if (gid === undefined) return;
      const group = groups[gid];
      (sec.sentences || []).forEach((s) => {
        idsOf(s).forEach((id) => {
          const f = READ.byId.get(id);
          if (!f || !f.work || group.seen.has(f.work)) return;
          group.seen.add(f.work);
          group.works.push({ work: f.work, title: f.title || "", year: f.year || "", tier: f.tier || "" });
        });
      });
    });

    const total = new Set(groups.flatMap((g) => g.works.map((w) => w.work))).size;
    host.innerHTML = '<p class="refs-total">一共用到 <b>' + total + "</b> 篇论文，分 "
      + groups.filter((g) => g.works.length).length + " 类。</p>"
      + groups.map((g) => {
        if (!g.works.length) return "";
        const rows = g.works.map((w, i) => (
          '<li><span class="ref-n">' + (i + 1) + "</span>"
          + '<a href="' + esc(w.work) + '" target="_blank" rel="noopener">' + esc(clip(w.title || w.work, 96)) + "</a>"
          + '<span class="ref-year">' + esc(w.year || "") + "</span></li>"
        )).join("");
        return '<section class="ref-group"><h3>' + esc(g.title) + ' <i>' + g.works.length + " 篇</i></h3><ol>" + rows + "</ol></section>";
      }).join("");
  }

  function drawFragments(ids, text) {
    const host = q("#drawer-body");
    if (!host) return;
    const items = ids.map((i) => READ.byId.get(i)).filter(Boolean);
    host.innerHTML = '<p class="quote-src">' + esc(clip(text, 140)) + "</p>"
      + items.map((f) => (
        "<div class=\"quote\"><p class=\"lit\">" + esc(f.literal || "") + "</p>"
        + '<p class="src">' + esc(clip(f.title || "", 80))
        + (f.tier === "abstract" ? " ｜ 摘要" : " ｜ 第 " + esc(f.page || "?") + " 页") + "</p></div>"
      )).join("");
  }

  function openDrawer(ids, text) {
    const d = q("#drawer");
    if (!d) return;
    drawFragments(ids, text);
    d.dataset.open = "1";
    d.setAttribute("aria-hidden", "false");
  }

  function closeDrawer() {
    const d = q("#drawer");
    if (!d) return;
    d.dataset.open = "0";
    d.setAttribute("aria-hidden", "true");
  }

  let EDIT = null;
  let EDIT_AI_CONTROLLER = null;

  function cancelAIRewrite() {
    if (EDIT_AI_CONTROLLER) EDIT_AI_CONTROLLER.abort();
    EDIT_AI_CONTROLLER = null;
    const run = q("#edit-ai-run");
    if (run) { run.disabled = false; run.removeAttribute("aria-busy"); }
    const save = q("#edit-save");
    if (save) save.disabled = false;
    const text = q("#edit-text");
    if (text) text.readOnly = false;
  }

  function openEdit(hit) {
    cancelAIRewrite();
    EDIT = hit;
    q("#selection-edit").hidden = true;
    q("#edit-orig").textContent = hit.text;
    q("#edit-text").value = hit.text;
    q("#edit-orig").scrollTop = 0;
    q("#edit-text").scrollTop = 0;
    q("#edit-ai-panel").hidden = true;
    q("#edit-ai-toggle").textContent = "让 AI 改";
    q("#edit-ai-toggle").setAttribute("aria-expanded", "false");
    q("#edit-ai-instruction").value = "";
    const rev = q("#edit-revert");
    const has = READ.edits.some((e) => hit.parts.some((part) => part.row.n === e.n));
    if (rev) rev.hidden = !has;
    const st = q("#edit-state2");
    if (st) st.textContent = "";
    openModal("edit-modal");
    q("#edit-text").focus({ preventScroll: true });
  }

  function closeEdit() {
    EDIT = null;
    closeModal("edit-modal");
  }

  function selectionInPaper() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    if (!/\S/.test(sel.toString())) return null;
    const range = sel.getRangeAt(0);
    const elementOf = (node) => node.nodeType === 1 ? node : node.parentElement;
    const start = elementOf(range.startContainer);
    const end = elementOf(range.endContainer);
    const body = q("#body");
    if (!body.contains(start) || !body.contains(end)) return null;
    const rect = range.getBoundingClientRect();
    const parts = [];
    body.querySelectorAll(".sent").forEach((node) => {
      if (!range.intersectsNode(node)) return;
      const selected = document.createRange();
      selected.selectNodeContents(node);
      if (range.compareBoundaryPoints(Range.START_TO_START, selected) > 0) {
        selected.setStart(range.startContainer, range.startOffset);
      }
      if (range.compareBoundaryPoints(Range.END_TO_END, selected) < 0) {
        selected.setEnd(range.endContainer, range.endOffset);
      }
      const text = selected.toString();
      if (!text) return;
      const row = READ.rows.find((entry) => entry.n === Number(node.dataset.n));
      if (!row) return;
      const prefix = document.createRange();
      prefix.selectNodeContents(node);
      prefix.setEnd(selected.startContainer, selected.startOffset);
      parts.push({ row, text, start: prefix.toString().length, before: node.textContent });
    });
    if (!parts.length) return null;
    return { text: parts.map((part) => part.text).join("\n\n"), parts, rect };
  }

  function updateBar() {
    q("#undo-edit").disabled = !READ.undo.length;
    q("#redo-edit").disabled = !READ.redo.length;
  }

  function exportArticle(format) {
    const art = String(READ.article || "");
    if (!art) return;
    let out = art;
    let hit = 0;
    let miss = 0;
    const replacements = [];
    READ.edits.forEach((e) => {
      const range = READ.articleRanges.get(e.n);
      const row = READ.rows.find((item) => item.n === e.n);
      const within = row ? row.s.s.indexOf(e.from) : -1;
      if (!range || within < 0) { miss += 1; return; }
      replacements.push({ start: range.start + within, end: range.start + within + e.from.length, text: e.to });
      hit += 1;
    });
    if (miss) {
      q("#edit-state").textContent = "导出已停止：有修改无法定位到原文，请先备份改写内容。";
      return;
    }
    replacements.sort((a, b) => b.start - a.start).forEach((replacement) => {
      out = out.slice(0, replacement.start) + replacement.text + out.slice(replacement.end);
    });
    const title = String((READ.draft && READ.draft.title) || "综述").replace(/[\\/:*?"<>|]+/g, "").slice(0, 60);
    const latex = format === "latex";
    const extension = latex ? ".tex" : ".md";
    const state = q("#edit-state");
    let content;
    try {
      content = latex ? window.ZongshuLatex(out, (READ.draft && READ.draft.title) || "综述") : out;
    } catch (_error) {
      if (state) state.textContent = "导出失败，请重试。";
      return;
    }
    const blob = new Blob([content], { type: (latex ? "application/x-tex" : "text/markdown") + ";charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = title + extension;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    if (state) state.textContent = "已导出 " + title + extension + "（含改动 " + hit + " 处"
      + (miss ? "，另有 " + miss + " 处没找到原文" : "") + "）";
  }

  async function bootRead() {
    bootPaperPicker();
    if (!await readInit()) {
      sayFallback();
      return;
    }
    buildToc();
    buildPaper();
    buildRefs();
    updateBar();
    if (READ.storageNotice) {
      const notice = document.createElement("p");
      notice.className = "read-storage-notice";
      notice.setAttribute("role", "status");
      notice.textContent = READ.storageNotice;
      q("#body").before(notice);
    }

    const body = q("#body");
    if (body) {
      body.addEventListener("click", (e) => {
        const sent = e.target.closest ? e.target.closest(".sent") : null;
        if (!sent) return;
        if (window.getSelection && String(window.getSelection()).length) return;
        const n = Number(sent.dataset.n);
        const row = READ.rows.find((r) => r.n === n);
        if (!row) return;
        const ids = sourceIdsOfRow(row);
        if (ids.length) openDrawer(ids, row.s.s || "");
      });
      const prompt = q("#selection-edit");
      const editOpen = q("#selection-edit-open");
      let pendingSelection = null;
      let selectionTimer;
      const showSelection = (event) => {
        if (event && event.target instanceof Node && prompt.contains(event.target)) return;
        if (!q("#edit-modal").hidden) { prompt.hidden = true; return; }
        const hit = selectionInPaper();
        pendingSelection = hit;
        if (!hit || hit.rect.bottom < 0 || hit.rect.top > window.innerHeight) { prompt.hidden = true; return; }
        q("#selection-edit-message").textContent = "已选中 " + hit.text.length + " 字，可以修改";
        editOpen.hidden = false;
        prompt.hidden = false;
        const box = prompt.getBoundingClientRect();
        const edge = remPixels(.75);
        const gap = remPixels(.625);
        prompt.style.left = Math.max(edge, Math.min(hit.rect.left, window.innerWidth - box.width - edge)) + "px";
        const below = hit.rect.bottom + gap;
        prompt.style.top = Math.max(edge, Math.min(below + box.height < window.innerHeight - edge ? below : hit.rect.top - box.height - gap,
          window.innerHeight - box.height - edge)) + "px";
      };
      document.addEventListener("selectionchange", () => {
        clearTimeout(selectionTimer);
        selectionTimer = setTimeout(showSelection, 100);
      });
      document.addEventListener("pointerup", showSelection);
      document.addEventListener("keyup", showSelection);
      window.addEventListener("scroll", showSelection, { passive: true });
      window.addEventListener("resize", showSelection);
      prompt.addEventListener("pointerdown", (event) => event.preventDefault());
      editOpen.addEventListener("click", () => {
        if (pendingSelection) openEdit(pendingSelection);
      });
    }

    const aiToggle = q("#edit-ai-toggle");
    aiToggle.addEventListener("click", () => {
      const panel = q("#edit-ai-panel");
      panel.hidden = !panel.hidden;
      aiToggle.textContent = panel.hidden ? "让 AI 改" : "手动修改";
      aiToggle.setAttribute("aria-expanded", String(!panel.hidden));
      if (panel.hidden) cancelAIRewrite();
      else q("#edit-ai-instruction").focus();
    });
    q("#edit-ai-run").addEventListener("click", async () => {
      if (!EDIT || EDIT_AI_CONTROLLER) return;
      const state = q("#edit-state2");
      const key = q("#edit-ai-key").value.trim();
      const url = q("#edit-ai-url").value.trim();
      const model = q("#edit-ai-model").value.trim();
      if (!key || !validServiceUrl(url) || !model) {
        state.textContent = "请先填写 AI 服务的 API key、有效 baseURL 和模型名称。";
        q("#edit-ai-settings").open = true;
        return;
      }
      const editing = EDIT;
      const controller = new AbortController();
      EDIT_AI_CONTROLLER = controller;
      const run = q("#edit-ai-run");
      run.disabled = true;
      run.setAttribute("aria-busy", "true");
      q("#edit-save").disabled = true;
      q("#edit-text").readOnly = true;
      state.textContent = "AI 正在改写…";
      try {
        const response = await fetch("/api/rewrite", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: editing.text, instruction: q("#edit-ai-instruction").value.trim(),
            config: { ai_key: key, ai_url: url, model } }),
          signal: AbortSignal.any([controller.signal, AbortSignal.timeout(150000)]),
        });
        if ((response.headers.get("Content-Type") || "").indexOf("application/json") < 0) throw new Error("改写服务未就绪，请重启本机服务后重试。");
        const payload = await response.json();
        if (EDIT !== editing || controller.signal.aborted) return;
        if (!response.ok) throw new Error(payload.error || "AI 改写失败。");
        if (typeof payload.text !== "string" || !payload.text.trim()) throw new Error("AI 没有返回可用的改写内容。");
        q("#edit-text").value = payload.text;
        state.textContent = "AI 改写已生成，请核对后保存；也可以继续手动调整。";
      } catch (error) {
        if (EDIT !== editing || controller.signal.aborted) return;
        state.textContent = error.name === "TimeoutError" ? "AI 改写超时，请重试。" : "AI 改写失败：" + error.message;
      } finally {
        if (EDIT_AI_CONTROLLER === controller) cancelAIRewrite();
      }
    });

    const save = q("#edit-save");
    if (save) {
      save.addEventListener("click", () => {
        if (!EDIT) return;
        const to = (q("#edit-text").value || "").trim();
        const st = q("#edit-state2");
        if (!to) {
          if (st) st.textContent = "请先填写修改后的内容。";
          return;
        }
        if (to === EDIT.text) {
          closeEdit();
          return;
        }
        const parts = EDIT.parts;
        const selectedRows = new Set(parts.map((part) => part.row.n));
        const previous = READ.edits.filter((edit) => selectedRows.has(edit.n));
        const batches = new Set(previous.map((edit) => edit.batch).filter(Boolean));
        const batch = "edit-" + Date.now();
        const sourceRows = Array.from(new Set(parts.map((part) => part.row.n)
          .concat(previous.flatMap((edit) => edit.sourceRows || [edit.n]))));
        // 保留逐段输出；合并/增删段落时，将替换内容放在选区起点，末尾未选文字留在原处。
        const paragraphs = to.split(/\n\s*\n/);
        const splitByRow = paragraphs.length === parts.length;
        const nextEdits = READ.edits.filter((edit) => !selectedRows.has(edit.n)).map((edit) => ({ ...edit }));
        nextEdits.forEach((edit) => { if (batches.has(edit.batch)) edit.batch = batch; });
        parts.forEach((part, index) => {
          const content = splitByRow ? paragraphs[index] : index === 0 ? to : "";
          const replacement = part.before.slice(0, part.start) + content + part.before.slice(part.start + part.text.length);
          const from = String(part.row.s.s || "");
          if (replacement !== from) nextEdits.push({ n: part.row.n, from, to: replacement, batch, sourceRows });
        });
        const nextUndo = READ.undo.concat([JSON.parse(JSON.stringify(READ.edits))]);
        if (!saveEdits(nextEdits, nextUndo, [])) {
          if (st) st.textContent = "保存失败，改动尚未应用。请检查浏览器存储空间后重试。";
          q("#edit-text").focus({ preventScroll: true });
          return;
        }
        READ.edits = nextEdits;
        READ.undo = nextUndo;
        READ.redo = [];
        closeEdit();
        buildPaper();
        updateBar();
      });
    }
    const cancel = q("#edit-cancel");
    if (cancel) cancel.addEventListener("click", closeEdit);
    const revert = q("#edit-revert");
    if (revert) {
      revert.addEventListener("click", () => {
        if (!EDIT) return;
        const selected = new Set(EDIT.parts.map((part) => part.row.n));
        const batches = new Set(READ.edits.filter((edit) => selected.has(edit.n)).map((edit) => edit.batch).filter(Boolean));
        const nextEdits = READ.edits.filter((edit) => !selected.has(edit.n) && !batches.has(edit.batch));
        const nextUndo = READ.undo.concat([JSON.parse(JSON.stringify(READ.edits))]);
        if (!saveEdits(nextEdits, nextUndo, [])) {
          q("#edit-state2").textContent = "还原未保存，当前修改仍保留。请检查浏览器存储空间后重试。";
          return;
        }
        READ.edits = nextEdits;
        READ.undo = nextUndo;
        READ.redo = [];
        closeEdit();
        buildPaper();
        updateBar();
      });
    }

    const exportBtn = q("#export-open");
    const exportMenu = q("#export-menu");
    if (exportBtn && exportMenu) {
      exportMenu.addEventListener("beforetoggle", (event) => {
        if (event.newState === "open") exportMenu.style.visibility = "hidden";
      });
      exportMenu.addEventListener("toggle", (event) => {
        const open = event.newState === "open";
        exportBtn.setAttribute("aria-expanded", String(open));
        if (!open) return;
        const trigger = exportBtn.getBoundingClientRect();
        const menu = exportMenu.getBoundingClientRect();
        const edge = remPixels(.75);
        const gap = remPixels(.5);
        exportMenu.style.left = Math.max(edge, Math.min(trigger.right - menu.width, window.innerWidth - menu.width - edge)) + "px";
        exportMenu.style.top = Math.max(edge, trigger.bottom + gap + menu.height <= window.innerHeight - edge
          ? trigger.bottom + gap : trigger.top - menu.height - gap) + "px";
        exportMenu.style.visibility = "visible";
        exportMenu.querySelector("button").focus({ preventScroll: true });
      });
      exportMenu.addEventListener("click", (event) => {
        const option = event.target.closest("[data-export]");
        if (!option) return;
        exportMenu.hidePopover();
        exportBtn.focus({ preventScroll: true });
        exportArticle(option.dataset.export);
      });
      const closeExport = () => { if (exportMenu.matches(":popover-open")) exportMenu.hidePopover(); };
      window.addEventListener("scroll", closeExport, { passive: true });
      window.addEventListener("resize", closeExport);
    }
    q("#undo-edit").addEventListener("click", () => restoreEdit("undo"));
    q("#redo-edit").addEventListener("click", () => restoreEdit("redo"));

    const toTop = q("#to-top");
    if (toTop) toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

    const rw = q(".readwrap");
    const tocToggle = q("#toc-toggle");
    const tocSide = q("#toc-side");
    if (rw && tocToggle && tocSide) {
      const setTocCollapsed = (collapsed) => {
        rw.classList.toggle("collapsed", collapsed);
        tocSide.inert = collapsed;
        tocToggle.setAttribute("aria-expanded", String(!collapsed));
        tocToggle.setAttribute("aria-label", collapsed ? "展开目录" : "收起目录");
        tocToggle.title = collapsed ? "展开目录" : "收起目录";
      };
      setTocCollapsed(window.matchMedia("(max-width: 56.25rem)").matches);
      tocToggle.addEventListener("click", () => setTocCollapsed(!rw.classList.contains("collapsed")));
    }

    const x = q("#drawer-x");
    if (x) x.addEventListener("click", closeDrawer);
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      closeDrawer();
      qa(".modal").forEach((m) => { if (!m.hidden) closeModal(m.id); });
    });
    qa(".modal").forEach((m) => {
      m.addEventListener("click", (e) => {
        if (e.target === m) closeModal(m.id);
      });
    });
  }

  /* ================================================================ 启动 */
  function boot() {
    bootNav();
    qa(".mail-link").forEach((a) => {
      const u = a.dataset.user;
      const d = a.dataset.domain;
      if (u && d) a.href = "mailto:" + u + "@" + d;
    });
    if (PAGE === "read") bootRead();
    else if (PAGE === "use") bootUse();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
