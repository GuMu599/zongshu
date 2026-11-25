/* 综枢 · 站点脚本（三页共用：首页 / 使用 / 产出） */
(function () {
  "use strict";

  const PAGE = document.body.dataset.page || "index";
  const q = (sel) => document.querySelector(sel);
  const qa = (sel) => Array.prototype.slice.call(document.querySelectorAll(sel));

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

  function sayFallback() {
    const node = q("#fallback");
    if (node) node.hidden = false;
  }

  /* ---------------------------------------------------------------- 顶栏 */
  function bootNav() {
    const top = q(".top");
    if (!top) return;
    const onScroll = () => {
      if (window.scrollY > 40) top.classList.add("island");
      else top.classList.remove("island");
    };
    const setVar = () => document.documentElement.style.setProperty("--nav-h", top.offsetHeight + "px");
    setVar();
    window.addEventListener("resize", setVar);
    const bar = q(".paperbar");
    const tick = () => {
      if (bar) bar.classList.toggle("on", window.scrollY > 8);
    };
    tick();
    onScroll();
    window.addEventListener("scroll", () => { onScroll(); tick(); }, { passive: true });
  }

  /* ================================================================ 使用页 */
  const RUN = (PAGE === "use") ? jsonOf("pkg-run") : null;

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
    document.body.classList.remove("modal-open");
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

    function wireItem(li, canDelete) {
      const btn = li.querySelector(".ds-trash");
      if (!btn) return;
      btn.hidden = false;
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (canDelete) {
          li.remove();
          if (trash) {
            const copy = li.cloneNode(true);
            const t = copy.querySelector(".ds-trash");
            if (t) { t.setAttribute("aria-label", "还原这篇综述"); t.title = "还原"; }
            trash.appendChild(copy);
            wireItem(copy, false);
          }
          if (trashBlock) trashBlock.hidden = false;
        } else {
          li.remove();
          if (history && !history.children.length) {
            const empty = document.createElement("li");
            empty.className = "empty";
            empty.innerHTML = "<span>还没有别的综述</span>";
            history.appendChild(empty);
          }
        }
      });
    }
    qa("#history li[data-id]").forEach((li) => wireItem(li, true));

    /* 设置入口：统一打开完整设置页；兼容带具体分区的数据入口 */
    const sections = { lib: "#set-lib", ai: "#set-ai", dir: "#set-dir" };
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

    function val(sel) {
      const el = q(sel);
      return el ? String(el.value || "") : "";
    }

    function libCheck() {
      const bad = [];
      if (!val("#apikey").trim()) bad.push("文献库的 key 还没填");
      if (!/^https?:\/\//.test(val("#apiurl").trim())) bad.push("文献库地址要以 http(s):// 开头");
      if (val("#aikey").trim() && !/^https?:\/\//.test(val("#aiurl").trim())) {
        bad.push("填了 AI 服务商的 key，就要一并填它的接口地址");
      }
      if (libState) libState.textContent = bad.join("；") + (bad.length ? "。" : "");
      return bad.length === 0;
    }

    ["#apikey", "#apiurl", "#aikey", "#aiurl", "#paperdir"].forEach((sel) => {
      const el = q(sel);
      if (el) el.addEventListener("input", libCheck);
    });

    if (libSave) {
      libSave.addEventListener("click", () => {
        if (!libCheck()) return;
        ds.dataset.library = "on";
        closeModal("lib-modal");
      });
    }
    if (libSkip) libSkip.addEventListener("click", () => closeModal("lib-modal"));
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

    const newChat = q("#new-chat");
    const chat = q("#chat");

    function bubble(role, html) {
      return '<div class="msg ' + role + '">' + html + "</div>";
    }

    function renderGreeting() {
      if (!chat) return;
      chat.innerHTML = "";
      chat.insertAdjacentHTML("beforeend", bubble("bot",
        '<p class="say">说一个具体方向，我来跑：找论文、核验原文、写成一篇。</p>'
        + '<p class="say">下面是「' + esc((RUN && RUN.theme) || "示例主题") + '」这一趟的完整过程，每段末尾是这一趟的真数。</p>'));
    }

    if (newChat) newChat.addEventListener("click", renderGreeting);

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

    function autosize() {
      if (!ask) return;
      ask.style.height = "auto";
      ask.style.height = Math.min(ask.scrollHeight, 180) + "px";
    }

    function send() {
      if (!chat) return;
      const text = (ask.value || "").trim();
      chat.insertAdjacentHTML("beforeend", bubble("me", "<p>" + esc(text || "（空白，按演示主题跑）") + "</p>"));
      const steps = (RUN && RUN.steps) || [];
      steps.forEach((st, i) => {
        chat.insertAdjacentHTML("beforeend", bubble("bot",
          '<p class="say st"><b>' + (i + 1) + "　" + esc(st.title) + "</b></p>"
          + "<p>" + esc(st.body) + "</p>"
          + (st.fact ? '<p class="fact">' + esc(st.fact) + "</p>" : "")));
      });
      chat.insertAdjacentHTML("beforeend", bubble("bot",
        '<p class="say">成稿在这边：<a href="read.html">打开这篇的产出</a>。换成你的方向，真跑的命令在这条下面。</p>'
        + '<p class="fact">python -m litreview plan --topic &lt;方向&gt; --requirements "&lt;你的要求&gt;"'
        + "，然后 review → extract → analyze → dossier。</p>"));
      chat.scrollTop = chat.scrollHeight;
      if (ask) {
        ask.value = "";
        autosize();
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
    }

    renderGreeting();
    if (location.hash === "#tutorial") openModal("tut-modal");
    else openModal("lib-modal");
  }

  /* ================================================================ 产出页 */
  const READ = {};

  function readInit() {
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
    READ.lsKey = "zongshu.read.edits";
    try {
      const raw = localStorage.getItem(READ.lsKey);
      if (raw) READ.edits = JSON.parse(raw) || [];
    } catch (e) {
      READ.edits = [];
    }
    if (!Array.isArray(READ.edits)) READ.edits = [];
    return true;
  }

  function idsOf(sent) {
    return (sent.anchors || []).map((a) => (typeof a === "string" ? a : a && a.id)).filter(Boolean);
  }

  function strength(ids) {
    if (!ids.length) return "none";
    const tiers = ids.map((i) => (READ.byId.get(i) || {}).tier);
    return tiers.every((t) => t === "abstract") ? "weak" : "full";
  }

  function saveEdits() {
    try {
      localStorage.setItem(READ.lsKey, JSON.stringify(READ.edits));
    } catch (e) {}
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
    READ.draft.sections.forEach((sec) => {
      const title = sec.title || "";
      const isSub = /^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      const a = document.createElement("a");
      a.href = "#sec-" + sec.id;
      a.className = isSub ? "sub" : "";
      a.textContent = title;
      a.addEventListener("click", () => {
        document.body.classList.remove("toc-open");
        const t = q("#toc-toggle");
        if (t) t.setAttribute("aria-expanded", "false");
      });
      toc.appendChild(a);
    });
  }

  function buildPaper() {
    const host = q("#body");
    if (!host) return;
    host.innerHTML = "";
    const h1 = document.createElement("h1");
    h1.textContent = READ.draft.title || "";
    host.appendChild(h1);

    READ.draft.sections.forEach((sec) => {
      const title = sec.title || "";
      const isSub = /^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      const h = document.createElement(isSub ? "h3" : "h2");
      h.id = "sec-" + sec.id;
      h.textContent = title;
      host.appendChild(h);
      if (!isSub) {
        const rule = document.createElement("div");
        rule.className = "sec-rule";
        host.appendChild(rule);
      }

      const rows = READ.rows.filter((r) => r.sec === sec);
      if (!rows.length) return;
      const p = document.createElement("p");
      p.className = "para";
      rows.forEach((r, idx) => {
        const ids = idsOf(r.s);
        const st = strength(ids);
        const ed = editedParts(r.n, r.s.s || "");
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
          sup.textContent = "归纳";
          p.appendChild(sup);
        }
        if (idx < rows.length - 1) p.appendChild(document.createTextNode(" "));
      });
      host.appendChild(p);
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

  function openEdit(selText, row) {
    EDIT = { text: selText, row: row };
    q("#edit-orig").textContent = selText;
    q("#edit-text").value = selText;
    const rev = q("#edit-revert");
    const has = READ.edits.some((e) => e.n === row.n && e.from === selText);
    if (rev) rev.hidden = !has;
    const st = q("#edit-state2");
    if (st) st.textContent = "";
    openModal("edit-modal");
  }

  function closeEdit() {
    EDIT = null;
    closeModal("edit-modal");
  }

  function selectionInSentence() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    const text = sel.toString();
    if (!text || !/\S/.test(text)) return null;
    let node = sel.anchorNode;
    if (node && node.nodeType === 3) node = node.parentNode;
    while (node && !(node.classList && node.classList.contains("sent"))) node = node.parentNode;
    if (!node) return null;
    const n = Number(node.dataset.n);
    const row = READ.rows.find((r) => r.n === n);
    if (!row) return null;
    if (String(row.s.s || "").indexOf(text) < 0) return null;
    return { text: text, row: row };
  }

  function updateBar() {
    const state = q("#edit-state");
    const reset = q("#reset-edits");
    const n = (READ.edits || []).length;
    if (state) state.textContent = n ? "已改 " + n + " 处" : "";
    if (reset) reset.hidden = !n;
  }

  function exportMarkdown() {
    const art = String(READ.article || "");
    if (!art) return;
    let out = art;
    let hit = 0;
    let miss = 0;
    READ.edits.forEach((e) => {
      const k = out.indexOf(e.from);
      if (k < 0) { miss += 1; return; }
      out = out.slice(0, k) + e.to + out.slice(k + e.from.length);
      hit += 1;
    });
    const title = String((READ.draft && READ.draft.title) || "综述").replace(/[\\/:*?"<>|]+/g, "").slice(0, 60);
    const blob = new Blob([out], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = title + ".md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    const state = q("#edit-state");
    if (state) state.textContent = "已导出 " + title + ".md（含改动 " + hit + " 处"
      + (miss ? "，另有 " + miss + " 处没找到原文" : "") + "）";
  }

  function bootRead() {
    if (!readInit()) {
      sayFallback();
      return;
    }
    buildToc();
    buildPaper();
    buildRefs();
    updateBar();

    const body = q("#body");
    if (body) {
      body.addEventListener("click", (e) => {
        const sent = e.target.closest ? e.target.closest(".sent") : null;
        if (!sent) return;
        if (window.getSelection && String(window.getSelection()).length) return;
        const n = Number(sent.dataset.n);
        const row = READ.rows.find((r) => r.n === n);
        if (!row) return;
        const ids = idsOf(row.s);
        if (ids.length) openDrawer(ids, row.s.s || "");
      });
      body.addEventListener("mouseup", () => {
        setTimeout(() => {
          const hit = selectionInSentence();
          if (hit) openEdit(hit.text, hit.row);
        }, 0);
      });
    }

    const save = q("#edit-save");
    if (save) {
      save.addEventListener("click", () => {
        if (!EDIT) return;
        const to = (q("#edit-text").value || "").trim();
        const st = q("#edit-state2");
        if (!to) {
          if (st) st.textContent = "先写一句要换成的话。";
          return;
        }
        if (to === EDIT.text) {
          closeEdit();
          return;
        }
        READ.edits.push({ n: EDIT.row.n, from: EDIT.text, to: to });
        saveEdits();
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
        READ.edits = READ.edits.filter((e) => !(e.n === EDIT.row.n && e.from === EDIT.text));
        saveEdits();
        closeEdit();
        buildPaper();
        updateBar();
      });
    }

    const exportBtn = q("#export-md");
    if (exportBtn) exportBtn.addEventListener("click", exportMarkdown);
    const resetBtn = q("#reset-edits");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        READ.edits = [];
        saveEdits();
        buildPaper();
        updateBar();
      });
    }

    const toTop = q("#to-top");
    if (toTop) toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

    const rw = q(".readwrap");
    const tocOpen = q("#toc-open");
    const tocClose = q("#toc-close");
    if (rw && tocOpen) tocOpen.addEventListener("click", () => rw.classList.remove("collapsed"));
    if (rw && tocClose) tocClose.addEventListener("click", () => rw.classList.add("collapsed"));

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
