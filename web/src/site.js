/* 综枢 · 站点脚本：首页 / API key 教程 / 文章阅读 */
(function () {
  "use strict";

  const PAGE = document.body.dataset.page || "index";
  const localReader = location.pathname.endsWith("/review.html");
  const READ = {};
  const localReviewHref = (path) => "review.html?path=" + encodeURIComponent(path);
  const q = (sel) => document.querySelector(sel);
  const qa = (sel) => Array.prototype.slice.call(document.querySelectorAll(sel));
  const remPixels = (value) => value * parseFloat(getComputedStyle(document.documentElement).fontSize);

  async function reviewRequest(url, options) {
    const response = await fetch(url, options);
    if (!(response.headers.get("content-type") || "").includes("application/json")) {
      throw new Error("请通过综枢本机服务打开这篇综述。");
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "本机阅读服务请求失败。");
    return data;
  }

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

  async function readInit() {
    if (localReader) {
      let path = new URLSearchParams(location.search).get("path");
      if (!path) {
        const { reviews } = await reviewRequest("/api/reviews");
        if (!reviews.length) throw new Error("还没有生成综述。");
        path = reviews[0].path;
      }
      const record = await reviewRequest("/api/review?path=" + encodeURIComponent(path));
      READ.local = record;
      READ.evidence = record.evidence;
      READ.article = record.content;
      READ.edits = [];
      indexLocalArticle(record);
      history.replaceState(null, "", localReviewHref(record.path) + location.hash);
      return true;
    }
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
          && (edit.sourceRows === undefined || (Array.isArray(edit.sourceRows)
            && edit.sourceRows.length > 0 && edit.sourceRows.every((n) => Number.isInteger(n)
              && READ.rows.some((item) => item.n === n))));
      });
    };
    try {
      const raw = localStorage.getItem(READ.lsKey);
      let saved = raw ? JSON.parse(raw) : null;
      if (!saved) saved = JSON.parse(localStorage.getItem("zongshu.read.edits." + encodeURIComponent(routeKey)) || "null");
      if (saved && saved.article === READ.article && validEdits(saved.edits)) {
        READ.edits = saved.edits;
      } else {
        if (saved) READ.storageNotice = "本地修改与当前文章不匹配或记录损坏，未应用；旧存储记录仍保留。";
      }
    } catch (_error) {
      READ.edits = [];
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

  async function saveEdits(edits) {
    if (READ.local) {
      await persistLocal(revisedArticle(edits));
      return;
    }
    try {
      localStorage.setItem(READ.lsKey, JSON.stringify({
        article: READ.article, edits,
      }));
    } catch (_error) {
      throw new Error("请检查浏览器存储空间后重试。");
    }
  }

  async function persistLocal(content) {
    if (READ.saving) throw new Error("正在保存，请稍候。");
    READ.saving = true;
    try {
      READ.local = await reviewRequest("/api/review", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: READ.local.path, version: READ.local.version, content }),
      });
    } finally {
      READ.saving = false;
    }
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

  function indexLocalArticle(record) {
    const sections = [];
    const tokens = marked.lexer(record.content);
    const first = tokens.find((token) => token.type !== "space");
    const hasTitle = first?.type === "heading" && first.depth === 1;
    READ.draft = { title: hasTitle ? first.text : record.path.split("/").at(-2) || "综述", sections };
    READ.rows = [];
    READ.articleRanges = new Map();
    const sources = READ.evidence?.sources;
    READ.byId = new Map((Array.isArray(sources) ? sources : [])
      .filter((source) => source && typeof source.id === "string").map((source) => [source.id, source]));
    READ.blocks = [];
    const raw = record.content;
    let offset = 0;
    let section;
    tokens.forEach((token) => {
      // Locate the token in the source rather than counting the lexer's normalized characters.
      const at = raw.indexOf(token.raw, offset);
      if (at >= 0) offset = at + token.raw.length;
      if (token.type === "heading") {
        if (hasTitle && token === first) return;
        const references = /^(参考文献|references|bibliography)$/i.test(token.text.trim());
        section = { id: sections.length + 1, title: token.text, level: token.depth, references, sentences: [] };
        sections.push(section);
      }
      const block = { token, section, rows: [] };
      READ.blocks.push(block);
      if (section?.references || at < 0 || token.type !== "paragraph") return;
      if (token.tokens.some((inline) => inline.type !== "text" || inline.raw !== inline.text)) return;
      const start = token.raw.indexOf(token.text);
      if (start < 0) return;
      for (const match of token.text.matchAll(/[^。！？]+[。！？]*|[。！？]+/g)) {
        const sentence = match[0];
        const linked = READ.evidence?.sentences?.[sentence.trim()];
        const anchors = Array.isArray(linked) ? linked.filter((id) => READ.byId.has(id)) : [];
        const s = { s: sentence, anchors };
        const row = { n: READ.rows.length + 1, s, sec: section };
        const begin = at + start + match.index;
        READ.articleRanges.set(row.n, { start: begin, end: begin + sentence.length });
        section?.sentences.push(s);
        READ.rows.push(row);
        block.rows.push(row);
      }
    });
  }

  function appendSentence(parent, row, spaced) {
    const ids = sourceIdsOfRow(row);
    const st = strength(ids);
    const ed = editedParts(row.n, row.s.s || "");
    if (!ed.segs.some((segment) => segment.t)) return;
    const span = document.createElement("span");
    span.className = "sent" + (ids.length ? " has-ev" : "") + (st === "weak" ? " weak" : "")
      + (st === "none" ? " narr" : "") + (ed.applied ? " edited" : "");
    span.id = "sent-" + row.n;
    span.dataset.n = row.n;
    ed.segs.forEach(({ t, c }) => {
      if (c) {
        const mark = document.createElement("mark");
        mark.className = "did";
        mark.textContent = t;
        span.appendChild(mark);
      } else span.appendChild(document.createTextNode(t));
    });
    parent.appendChild(span);
    if (st !== "full") {
      const sup = document.createElement("sup");
      sup.className = "mk " + (st === "weak" ? "weak" : "narr");
      sup.textContent = st === "weak" ? "摘要" : "AI 归纳";
      parent.appendChild(sup);
    }
    if (spaced) parent.appendChild(document.createTextNode(" "));
  }

  function buildLocalPaper(host) {
    q("#paper-title").textContent = READ.draft.title;
    document.title = READ.draft.title + " · 论文";
    const refs = q("#refs-body");
    refs.replaceChildren();
    q("#refs .refs-lead").hidden = true;
    let container = host;
    READ.blocks.forEach(({ token, section, rows }) => {
      if (token.type === "space") return;
      if (token.type === "heading") {
        if (section.references) {
          q("#refs h2").id = "sec-" + section.id;
          container = refs;
          return;
        }
        container = document.createElement("section");
        container.className = "read-section level-" + section.level;
        host.appendChild(container);
        const heading = document.createElement("h" + section.level);
        heading.id = "sec-" + section.id;
        heading.textContent = section.title;
        container.appendChild(heading);
        if (section.level <= 2) {
          const rule = document.createElement("div");
          rule.className = "sec-rule";
          container.appendChild(rule);
        }
      } else if (rows.length) {
        const paragraph = document.createElement("p");
        paragraph.className = "para";
        rows.forEach((row) => appendSentence(paragraph, row, false));
        container.appendChild(paragraph);
      } else addMarkdown(container, token.raw);
    });
    q("#refs").hidden = !refs.childElementCount;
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
      const isSub = sec.level ? sec.level > 2 && !sec.references : /^\s*\d{1,2}[.．]\d{1,2}/.test(item.title);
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
    if (READ.local) {
      buildLocalPaper(host);
      return;
    }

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
        rows.forEach((row, index) => appendSentence(p, row, index < rows.length - 1));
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
        + (f.tier === "abstract" ? " ｜ 摘要" : " ｜ 第 " + esc(f.page || "?") + " 页")
        + (READ.local && /^https?:\/\//i.test(f.work) ? ' ｜ <a href="' + esc(f.work) + '" target="_blank" rel="noopener noreferrer">查看文献</a>' : "")
        + "</p></div>"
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
    q("#edit-title").textContent = "改这一处";
    q("#edit-modal .modal-lead").textContent = "左边是选中的正文，右边写修改后的内容，可一次修改多句、多段。章节标题与引用标记保留，改动同步到页面和导出。";
    q("#selection-edit").hidden = true;
    q("#edit-orig").textContent = hit.text;
    q("#edit-text").value = hit.text;
    q("#edit-orig").scrollTop = 0;
    q("#edit-text").scrollTop = 0;
    q("#edit-ai-panel").hidden = true;
    q("#edit-ai-toggle").hidden = false;
    q("#edit-ai-toggle").textContent = "让 AI 改";
    q("#edit-ai-toggle").setAttribute("aria-expanded", "false");
    q("#edit-ai-instruction").value = "";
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

  function revisedArticle(edits) {
    const art = String(READ.article || "");
    let out = art;
    const replacements = [];
    edits.forEach((e) => {
      const range = READ.articleRanges.get(e.n);
      const row = READ.rows.find((item) => item.n === e.n);
      const within = row ? row.s.s.indexOf(e.from) : -1;
      if (!range || within < 0) throw new Error("有修改无法定位到原文。请保留改写内容后重试。");
      replacements.push({ start: range.start + within, end: range.start + within + e.from.length, text: e.to });
    });
    replacements.sort((a, b) => b.start - a.start).forEach((replacement) => {
      out = out.slice(0, replacement.start) + replacement.text + out.slice(replacement.end);
    });
    return out;
  }

  function showReadStatus(message) {
    const state = q("#read-status");
    state.textContent = message;
    state.hidden = false;
  }

  async function exportArticle(format) {
    if (!READ.article || READ.saving) return;
    const title = READ.draft.title.replace(/[\\/:*?"<>|]+/g, "").slice(0, 60) || "综述";
    const latex = format === "latex";
    const extension = format === "word" ? ".docx" : latex ? ".tex" : ".md";
    const state = q("#edit-state");
    let blob;
    try {
      if (format === "word") {
        const url = "/api/review.docx?path=" + encodeURIComponent(READ.local.path)
          + "&version=" + encodeURIComponent(READ.local.version);
        const response = await fetch(url);
        if (!response.ok) throw new Error((await response.json()).error);
        if (!(response.headers.get("content-type") || "").includes("wordprocessingml.document")) {
          throw new Error("本机服务没有返回 Word 文件。");
        }
        blob = await response.blob();
      } else {
        const out = revisedArticle(READ.edits);
        const content = latex ? window.ZongshuLatex(out, READ.draft.title || "综述") : out;
        blob = new Blob([content], { type: (latex ? "application/x-tex" : "text/markdown") + ";charset=utf-8" });
      }
    } catch (error) {
      showReadStatus("导出失败。" + error.message);
      return;
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = title + extension;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    if (state) state.textContent = "已导出 " + title + extension;
  }

  async function bootRead() {
    try {
      if (!await readInit()) { sayFallback(); return; }
    } catch (error) {
      q("#fallback").textContent = error.message;
      sayFallback();
      return;
    }
    buildToc();
    buildPaper();
    if (READ.local) {
      q("#export-docx").hidden = false;
      q("#drawer-title").textContent = "引用来源";
    } else buildRefs();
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
      save.addEventListener("click", async () => {
        if (!EDIT || READ.saving) return;
        const value = q("#edit-text").value;
        const to = value.trim();
        const st = q("#edit-state2");
        if (!to.trim()) {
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
        const sourceRows = Array.from(new Set(parts.map((part) => part.row.n)
          .concat(previous.flatMap((edit) => edit.sourceRows || [edit.n]))));
        // 保留逐段输出；合并/增删段落时，将替换内容放在选区起点，末尾未选文字留在原处。
        const paragraphs = to.split(/\n\s*\n/);
        const splitByRow = paragraphs.length === parts.length;
        const nextEdits = READ.edits.filter((edit) => !selectedRows.has(edit.n)).map((edit) => ({ ...edit }));
        parts.forEach((part, index) => {
          const content = splitByRow ? paragraphs[index] : index === 0 ? to : "";
          const replacement = part.before.slice(0, part.start) + content + part.before.slice(part.start + part.text.length);
          const from = String(part.row.s.s || "");
          if (replacement !== from) nextEdits.push({ n: part.row.n, from, to: replacement, sourceRows });
        });
        try {
          await saveEdits(nextEdits);
        } catch (error) {
          if (st) st.textContent = error.message;
          q("#edit-text").focus({ preventScroll: true });
          return;
        }
        READ.edits = nextEdits;
        closeEdit();
        buildPaper();
        if (READ.local) showReadStatus("已保存到本地 Markdown");
      });
    }
    const cancel = q("#edit-cancel");
    if (cancel) cancel.addEventListener("click", closeEdit);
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
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
