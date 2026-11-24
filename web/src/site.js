/* 综迹 · 站点脚本（三个页面共用：首页 index / 使用 use / 文章预览 read） */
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
    const f = q("#fallback");
    if (f) f.hidden = false;
  }

  /* ============================================================ 文章预览页 */

  const READ = {};

  function readInit() {
    READ.draft = jsonOf("pkg-draft");
    READ.frags = jsonOf("pkg-anchors");
    READ.article = textOf("pkg-article");
    if (!READ.draft || !READ.frags) return false;
    READ.byId = new Map();
    READ.frags.forEach((f) => READ.byId.set(f.id, f));
    return true;
  }

  function idsOf(sent) {
    return (sent.anchors || []).map((a) => (typeof a === "string" ? a : a && a.id)).filter(Boolean);
  }

  /* 一句话的证据强度：全部片段都来自摘要 → weak；有正文页片段 → full；没片段 → none */
  function strength(ids) {
    if (!ids.length) return "none";
    const tiers = ids.map((i) => (READ.byId.get(i) || {}).tier);
    return tiers.every((t) => t === "abstract") ? "weak" : "full";
  }

  function countIssues() {
    let weakSent = 0;
    let narr = 0;
    let absFrags = 0;
    const absWorks = new Set();
    ((READ.draft.sections) || []).forEach((sec) => {
      (sec.sentences || []).forEach((s) => {
        const st = strength(idsOf(s));
        if (st === "none") narr += 1;
        if (st === "weak") weakSent += 1;
      });
    });
    READ.frags.forEach((f) => {
      if (f.tier === "abstract") {
        absFrags += 1;
        absWorks.add(f.work);
      }
    });
    return { narr, weakSent, absFrags, absWorks: absWorks.size };
  }

  /* -------- 框选改稿：改动只存这台浏览器的本地存储，不上传 */

  const LS = "zongji.read.edits";

  function fp() {
    return [String(READ.draft && READ.draft.title || "").slice(0, 40),
            (READ.draft && READ.draft.sections || []).length,
            String(READ.article || "").length].join("|");
  }

  function loadEdits() {
    READ.edits = [];
    READ.lsKey = LS + ":" + fp();
    try { const raw = localStorage.getItem(READ.lsKey); if (raw) READ.edits = JSON.parse(raw) || []; } catch (e) {}
    if (!Array.isArray(READ.edits)) READ.edits = [];
  }

  function saveEdits() {
    try { localStorage.setItem(READ.lsKey, JSON.stringify(READ.edits)); } catch (e) {}
  }

  function editedSegments(n, base) {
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

  let PICK = null;
  let EDITOR = null;

  function sentOf(node) {
    while (node && node.nodeName !== "P") node = node.parentNode;
    return node && node.classList && node.classList.contains("sent") ? node : null;
  }

  function hidePick() {
    PICK = null;
    const bar = q("#pick");
    if (bar) bar.hidden = true;
  }

  function showPick(rect) {
    const bar = q("#pick");
    if (!bar) return;
    bar.hidden = false;
    const vw = window.innerWidth, vh = window.innerHeight;
    const left = Math.max(8, Math.min(vw - bar.offsetWidth - 8, rect.left));
    const top = Math.max(8, Math.min(vh - bar.offsetHeight - 8, rect.bottom + 6));
    bar.style.left = left + "px";
    bar.style.top = top + "px";
  }

  function pickSelection() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return hidePick();
    const txt = sel.toString();
    if (!txt || !/\S/.test(txt)) return hidePick();
    const a = sentOf(sel.anchorNode), b = sentOf(sel.focusNode);
    if (!a || a !== b) return hidePick();
    const n = Number(String(a.id || "").replace("sent-", ""));
    const row = READ.rows && READ.rows.get(n);
    if (!row) return hidePick();
    PICK = { n, from: txt, el: a, row };
    const hint = q("#pick-hint");
    if (hint) hint.textContent = "已选 " + txt.length + " 字";
    const r = sel.getRangeAt(0).getBoundingClientRect();
    showPick(r);
  }

  function closeEditor() {
    if (EDITOR && EDITOR.parentNode) EDITOR.parentNode.removeChild(EDITOR);
    EDITOR = null;
  }

  function openEditor() {
    if (!PICK) return;
    closeEditor();
    const div = document.createElement("div");
    div.className = "editor";
    const ta = document.createElement("textarea");
    ta.rows = 3;
    ta.value = PICK.from;
    const row = document.createElement("div");
    row.className = "row";
    const save = document.createElement("button");
    save.type = "button";
    save.className = "btn mini";
    save.textContent = "保存";
    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.className = "btn mini ghost";
    cancel.textContent = "取消";
    const revert = document.createElement("button");
    revert.type = "button";
    revert.className = "btn mini ghost";
    revert.textContent = "还原这句";
    const note = document.createElement("span");
    note.className = "note";
    note.textContent = "框住的内容会原样替换，不改其他部分。";
    row.appendChild(save);
    row.appendChild(cancel);
    row.appendChild(revert);
    row.appendChild(note);
    div.appendChild(ta);
    div.appendChild(row);
    PICK.el.parentNode.insertBefore(div, PICK.el.nextSibling);
    EDITOR = div;
    ta.focus();
    save.addEventListener("click", () => {
      const to = ta.value;
      if (to === PICK.from) { closeEditor(); return; }
      const base = PICK.row.s.s;
      if (base.indexOf(PICK.from) < 0) {
        note.textContent = "框住的内容跨了改动边界，请重新框住要替换的整段。";
        return;
      }
      READ.edits.push({ n: PICK.n, from: PICK.from, to });
      saveEdits();
      closeEditor();
      closeDrawer();
      buildReading();
      buildIssues();
      updateBar();
    });
    cancel.addEventListener("click", closeEditor);
    revert.addEventListener("click", () => {
      READ.edits = READ.edits.filter((e) => e.nn !== PICK.n || e.from !== PICK.from);
      saveEdits();
      closeEditor();
      buildReading();
      buildIssues();
      updateBar();
    });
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
    let out = art, hit = 0, miss = 0;
    READ.edits.forEach((e) => {
      const k = out.indexOf(e.from);
      if (k < 0) { miss += 1; return; }
      out = out.slice(0, k) + e.to + out.slice(k + e.from.length);
      hit += 1;
    });
    const title = String(READ.draft && READ.draft.title || "综述").replace(/[\\/:*?"<>|]+/g, "").slice(0, 60);
    const blob = new Blob([out], { type: "text/markdown;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = title + ".md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    const state = q("#edit-state");
    if (state) {
      state.textContent = "已导出 " + title + ".md（含你改的 " + hit + " 处）"
        + (miss ? "；另有 " + miss + " 处改动在成稿原文里找不到，没进这个文件。" : "。");
    }
  }

  function resetAllEdits() {
    READ.edits = [];
    saveEdits();
    closeEditor();
    hidePick();
    buildReading();
    buildIssues();
    updateBar();
  }

  /* -------- 原文片段抽屉 */

  let lastTrigger = null;

  function drawerOpen() {
    const d = q("#drawer");
    return !!d && d.dataset.open === "1";
  }

  function closeDrawer() {
    const d = q("#drawer");
    if (!d || !drawerOpen()) return;
    d.dataset.open = "0";
    d.setAttribute("aria-hidden", "true");
    qa(".ev.open").forEach((n) => n.classList.remove("open"));
    if (lastTrigger && lastTrigger.focus) lastTrigger.focus();
    lastTrigger = null;
  }

  function badges(f) {
    const out = [];
    out.push(f.tier === "abstract"
      ? '<span class="badge">只有摘要 · 不给页码</span>'
      : '<span class="badge full">正文第 ' + esc(f.page) + " 页</span>");
    if (f.tier === "abstract" && /…\s*$/.test(String(f.literal || ""))) {
      out.push('<span class="badge trunc">摘要节选（前缀逐字）</span>');
    }
    return out.join("");
  }

  function numberEcho(sentence, ids) {
    const nums = String(sentence).match(/[0-9]+(?:[.,][0-9]+)?/g) || [];
    if (!nums.length) return null;
    const pool = ids.map((i) => (READ.byId.get(i) || {}).literal || "").join("\n");
    const hit = nums.filter((n) => pool.indexOf(n) >= 0);
    return { total: nums.length, found: hit.length, miss: nums.filter((n) => hit.indexOf(n) < 0) };
  }

  function openDrawer(ids, trigger, text) {
    const d = q("#drawer");
    if (!d) return;
    const items = ids.map((i) => READ.byId.get(i)).filter(Boolean);
    if (!items.length) return;
    lastTrigger = trigger || null;
    const echo = numberEcho(text || "", ids);
    const head = '<p class="hint">这句话引自下面 ' + items.length + ' 段原文。片段是一字一字截出来的，'
      + "后面的页码是文献自己排的页码；「只有摘要」那条只能证明摘要里有这段，不能证明正文也这么写。</p>";
    const echoLine = echo
      ? '<p class="hint">数字对照：这句话里 ' + echo.total + " 个数字串，" + echo.found + " 个能在上面原文里读到"
        + (echo.miss.length
          ? "；另外 " + echo.miss.length + " 个（" + esc(echo.miss.slice(0, 8).join("、")) + "）是本句自己的合并或换算，原文没有这个写法。</p>"
          : "。</p>")
      : "";
    q("#drawer-body").innerHTML = head + echoLine + items.map((f) => {
      const link = /^https?:\/\//.test(String(f.work || ""))
        ? '<p class="src"><a href="' + esc(f.work) + '" target="_blank" rel="noopener">这篇研究的记录 ↗</a></p>'
        : "";
      return '<article class="quote">'
        + '<p class="src"><b>' + esc(clip(f.title, 170)) + "</b>（" + esc(f.year || "年份未标") + "）</p>"
        + '<p class="lit">' + esc(f.literal) + "</p>"
        + '<div class="badges">' + badges(f) + "</div>" + link + "</article>";
    }).join("");
    d.dataset.open = "1";
    d.setAttribute("aria-hidden", "false");
    if (trigger && trigger.classList) trigger.classList.add("open");
    q("#drawer-x").focus();
  }

  /* -------- 正文与目录 */

  function buildReading() {
    const toc = q("#toc");
    const body = q("#body");
    if (!toc || !body) return;
    body.innerHTML = "";
    toc.innerHTML = "";
    READ.rows = new Map();
    const h1 = document.createElement("h1");
    h1.textContent = READ.draft.title || "";
    body.appendChild(h1);
    let no = 0;
    READ.draft.sections.forEach((sec) => {
      const rows = (sec.sentences || []).map((s) => {
        no += 1;
        return { s, ids: idsOf(s), n: no };
      });
      if (!rows.length) return;
      const withEv = rows.filter((r) => r.ids.length).length;
      const title = sec.title || "";
      const isSub = /^\s*\d{1,2}[.．]\d{1,2}/.test(title);
      const h = document.createElement(isSub ? "h3" : "h2");
      h.id = "sec-" + sec.id;
      h.textContent = title;
      body.appendChild(h);

      const link = document.createElement("a");
      link.href = "#sec-" + sec.id;
      link.className = isSub ? "sub" : "";
      link.innerHTML = esc(isSub ? title.replace(/^\s*\d{1,2}[.．]\d{1,2}\s*/, "") : title)
        + '<span class="n">' + withEv + "/" + rows.length + "</span>";
      toc.appendChild(link);

      rows.forEach((r) => {
        const st = strength(r.ids);
        const ed = editedSegments(r.n, r.s.s);
        const p = document.createElement("p");
        p.className = "sent" + (r.ids.length ? " has-ev" : "") + (st === "weak" ? " weak" : "")
          + (ed.applied ? " edited" : "");
        p.id = "sent-" + r.n;
        if (r.ids.length) {
          const span = document.createElement("span");
          span.className = "ev";
          span.tabIndex = 0;
          span.setAttribute("role", "button");
          span.setAttribute("aria-controls", "drawer");
          span.title = "点开看这句话引的原文";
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
          const tag = document.createElement("span");
          tag.className = "tag" + (st === "weak" ? " weak" : "") + (ed.applied ? " edited" : "");
          tag.textContent = ed.applied ? "你改过" : (st === "weak" ? "只有摘要" : r.ids.length + " 段原文");
          p.appendChild(tag);
          const fire = () => openDrawer(r.ids, span, r.s.s);
          span.addEventListener("click", fire);
          span.addEventListener("keydown", (e) => {
            if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") {
              e.preventDefault();
              fire();
            }
          });
        } else {
          ed.segs.forEach((sg) => {
            if (sg.c) {
              const m = document.createElement("mark");
              m.className = "did";
              m.textContent = sg.t;
              p.appendChild(m);
            } else {
              p.appendChild(document.createTextNode(sg.t));
            }
          });
          const tag = document.createElement("span");
          tag.className = "tag narr" + (ed.applied ? " edited" : "");
          tag.textContent = ed.applied ? "你改过" : "自己的归纳";
          p.appendChild(tag);
        }
        body.appendChild(p);
        READ.rows.set(r.n, { s: r.s, ids: r.ids, p, applied: ed.applied });
      });
    });
  }

  /* -------- 哪里还不好 */

  function buildIssues() {
    const host = q("#issues");
    if (!host) return;
    const c = countIssues();
    const st = (q("#read-stats") || {}).dataset || {};
    const fields = Number(st.fields || 0);
    const fieldsOk = Number(st.fieldsOk || 0);
    const items = [];
    if (c.absFrags) {
      items.push(["只有摘要", "有 " + c.absFrags + " 段片段只来自文献摘要，涉及 " + c.absWorks
        + " 篇研究。这些句子只陈述结论，正文里才有的细节（样本量、剂量、随访长度）不会出现在页面上。"]);
    }
    if (c.narr) {
      items.push(["未挂原文", "有 " + c.narr + " 句是把多篇研究合在一起说，页面上标着「自己的归纳」，"
        + "点开没有原文片段。要拿去用，建议回查它们合并的原始研究。"]);
    }
    if (fields !== fieldsOk) {
      items.push(["数值对不上", fields + " 个数值位置里有 " + (fields - fieldsOk)
        + " 个切不出与原文相同的字符串——这类句子不能当证据引用。"]);
    }
    if (READ.rows) {
      let editedSent = 0;
      READ.rows.forEach((row) => { if (row.applied) editedSent += 1; });
      if (editedSent) {
        items.push(["你改过的句子", "这一版里你手工改了 " + editedSent + " 句（共 "
          + READ.edits.length + " 处）。改动只存在这台浏览器的本地存储里，不上传、不写回仓内文件；"
          + "导出 Markdown 时会带上它们，但改过的句子不再等于成稿里那句原文，页面上用黄底标出。"]);
      }
    }
    if (!items.length) {
      host.innerHTML = '<p class="issue ok">这一版没有发现「只有摘要」「未挂原文」「数值对不上」这三类问题。</p>';
      return;
    }
    host.innerHTML = '<h2>这篇还有哪些地方不够硬</h2>'
      + items.map((x) => '<div class="issue card"><b>' + esc(x[0]) + "</b><p>" + esc(x[1]) + "</p></div>").join("");
  }

  /* -------- Markdown 成稿与参考文献出链 */

  const RE_DOI = /DOI[:：]\s*(10\.\d{4,9}\/[^\s"'<>;]+)/i;

  function inlineMd(s) {
    return esc(s)
      .replace(/&lt;sup&gt;(\[[0-9]{1,3}\])&lt;\/sup&gt;/g,
        '<sup><a href="#ref-$1">$1</a></sup>')
      .replace(/\*/g, "");
  }

  /* 一条参考文献的出链：页码里已点名的 DOI 优先，其次这篇在文献库里的记录地址 */
  function refLink(line, idx) {
    const doi = (line.match(RE_DOI) || [])[1];
    if (doi) return "https://doi.org/" + doi;
    const alt = String((READ.draft.references || [])[idx - 1] || "");
    return /^https?:\/\/[^\s"'<>]+$/.test(alt) ? alt : "";
  }

  function mdToHtml(md) {
    const lines = String(md).split("\n");
    const out = [];
    let table = [];
    let inRefs = false;
    let refNo = 0;

    function flushTable() {
      if (table.length > 1) {
        out.push("<table><thead><tr>" + table[0].map((c) => "<th>" + inlineMd(c) + "</th>").join("")
          + "</tr></thead><tbody>"
          + table.slice(1).map((row) => "<tr>" + row.map((c) => "<td>" + inlineMd(c) + "</td>").join("") + "</tr>").join("")
          + "</tbody></table>");
      }
      table = [];
    }

    lines.forEach((raw) => {
      const line = raw.trim();
      if (/^\|/.test(line)) {
        if (/^\|[\s:|-]+\|$/.test(line)) return;
        table.push(line.replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim()));
        return;
      }
      flushTable();
      if (!line) return;
      if (/^### /.test(line)) {
        if (inRefs) { out.push("</ol>"); inRefs = false; }
        out.push("<h3>" + inlineMd(line.slice(4)) + "</h3>");
      } else if (/^## /.test(line)) {
        if (inRefs) { out.push("</ol>"); inRefs = false; }
        out.push("<h2 id=\"" + (line.indexOf("参考文献") >= 0 ? "refs" : "h") + "\">" + inlineMd(line.slice(3)) + "</h2>");
      } else if (/^# /.test(line)) {
        if (inRefs) { out.push("</ol>"); inRefs = false; }
        out.push("<h1>" + inlineMd(line.slice(2)) + "</h1>");
      } else if (/^\[(\d{1,3})\]\s/.test(line)) {
        if (!inRefs) { out.push('<ol class="refs">'); inRefs = true; }
        refNo += 1;
        const n = (line.match(/^\[(\d{1,3})\]/) || [])[1];
        const url = refLink(line, Number(n) || refNo);
        const txt = line.replace(/^\[(\d{1,3})\]\s*/, "");
        out.push('<li id="ref-' + esc(n) + '">' + inlineMd(txt)
          + (url ? ' <a class="ref-out" href="' + esc(url) + '" target="_blank" rel="noopener">原文记录 ↗</a>'
            : ' <span class="mini">（这篇没有公开记录地址）</span>')
          + "</li>");
      } else {
        if (inRefs) { out.push("</ol>"); inRefs = false; }
        out.push("<p>" + inlineMd(line) + "</p>");
      }
    });
    flushTable();
    if (inRefs) out.push("</ol>");
    return out.join("\n");
  }

  function buildFulltext() {
    const host = q("#fulltext-body");
    if (!host || !READ.article) return;
    host.innerHTML = '<article class="paper card md">' + mdToHtml(READ.article) + "</article>";
  }

  function bootRead() {
    if (!readInit()) {
      sayFallback();
      return;
    }
    loadEdits();
    buildReading();
    buildIssues();
    buildFulltext();
    updateBar();

    const toggle = q("#only-soft");
    if (toggle) {
      toggle.addEventListener("change", () => document.body.classList.toggle("hide-soft", toggle.checked));
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (drawerOpen()) closeDrawer();
        if (EDITOR) closeEditor();
        hidePick();
      }
    });
    const x = q("#drawer-x");
    if (x) x.addEventListener("click", closeDrawer);
    qa(".nav a").forEach((a) => a.addEventListener("click", closeDrawer));

    document.addEventListener("mouseup", () => setTimeout(pickSelection, 0));
    document.addEventListener("keyup", (e) => {
      if (e.shiftKey) setTimeout(pickSelection, 0);
    });
    const pickBtn = q("#pick-edit");
    if (pickBtn) pickBtn.addEventListener("click", openEditor);

    const exportBtn = q("#export-md");
    if (exportBtn) exportBtn.addEventListener("click", exportMarkdown);
    const resetBtn = q("#reset-edits");
    if (resetBtn) resetBtn.addEventListener("click", () => {
      if (confirm("还原全部改动？改动只存在这台浏览器的本地存储里，确认后会清掉。")) resetAllEdits();
    });
  }

  /* ============================================================ 使用页（对话式，不滚动） */

  const RUN = jsonOf("pkg-run");

  function bubble(role, html) {
    return '<div class="msg ' + role + '">' + html + "</div>";
  }

  function useReplay() {
    const log = q("#chat");
    if (!log) return;
    const ask = q("#ask").value.trim();
    log.innerHTML = "";
    log.insertAdjacentHTML("beforeend",
      bubble("me", "<p>" + esc(ask || "（没填方向，这里用示例主题）</p>")));
    const steps = (RUN && RUN.steps) || [];
    const type = (RUN && RUN.theme) || "";
    if (ask && type && ask !== type) {
      log.insertAdjacentHTML("beforeend",
        bubble("bot", "<p>这个页面带的是「" + esc(type) + "」这一趟的完整过程，用来演示工具会怎么读你的方向。"
          + "换成你的方向要真跑一次，命令在每条回答末尾。</p>"));
    }
    steps.forEach((st, i) => {
      log.insertAdjacentHTML("beforeend", bubble("bot",
        '<p class="st-h"><b>' + (i + 1) + "　" + esc(st.title) + "</b></p>"
        + "<p>" + esc(st.body) + "</p>"
        + (st.fact ? '<p class="fact">' + esc(st.fact) + "</p>" : "")));
    });
    log.insertAdjacentHTML("beforeend", bubble("bot",
      '<p>成品在这里，可以直接改：<a href="read.html">读这篇综述</a>。</p>'
      + '<p class="fact">真跑一次（本机）：python -m litreview plan --topic &lt;方向&gt; --requirements "&lt;你的要求&gt;"'
      + "，然后 review → extract → analyze → dossier。</p>"));
    log.scrollTop = log.scrollHeight;
  }

  function bootUse() {
    const ask = q("#ask");
    const run = q("#run");
    if (!ask || !run) return;
    if (RUN) ask.value = RUN.theme || "";
    run.addEventListener("click", useReplay);
    ask.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        useReplay();
      }
    });

    const key = q("#apikey");
    const url = q("#apiurl");
    const mail = q("#mailto");
    const hint = q("#key-state");
    const check = () => {
      const k = (key.value || "").trim();
      const u = (url.value || "").trim();
      const m = (mail.value || "").trim();
      const bad = [];
      if (!k) bad.push("API key 还没填");
      else if (!/^https?:\/\//.test(u)) bad.push("接口地址要写成 http(s):// 开头");
      else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(m)) bad.push("建议填注册邮箱：公开接口按邮箱排队，留了邮箱请求才稳");
      hint.textContent = bad.length
        ? bad.join("；") + "。补齐之后这一趟才连得上文献库。"
        : "填全了。key 只留在这个页面里，不写进文件、不发给本站以外的任何地址。";
    };
    [key, url, mail].forEach((n) => {
      if (n) {
        n.addEventListener("input", check);
        n.addEventListener("change", check);
      }
    });
    check();

    const fold = q("#key-help");
    if (fold) {
      fold.addEventListener("click", () => {
        const open = fold.getAttribute("aria-expanded") === "true";
        fold.setAttribute("aria-expanded", open ? "false" : "true");
        q("#key-doc").hidden = open;
      });
    }
    useReplay();
  }

  /* ============================================================ 启动 */

  function boot() {
    if (PAGE === "read") bootRead();
    else if (PAGE === "use") bootUse();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
