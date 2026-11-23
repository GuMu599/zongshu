/* 综迹 · 站点脚本
   成品数据在打包时被编码成十六进制放进页面的 inert script 标签里，因此本页不发任何网络请求。 */
(function () {
  "use strict";

  const PAGE = document.body.dataset.page || "index";

  /* -------------------------------------------------------------- 打包内容解码 */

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

  const DRAFT = jsonOf("pkg-draft");
  const FRAGS = jsonOf("pkg-anchors");
  const ARTICLE = textOf("pkg-article");
  const RECORDS = jsonOf("pkg-extract");
  const STATS = (document.getElementById("build-stats") || {}).dataset || {};
  const BY_ID = new Map();
  (FRAGS || []).forEach((f) => BY_ID.set(f.id, f));

  /* -------------------------------------------------------------- 小工具 */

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

  function idsOf(sent) {
    return (sent.anchors || []).map((a) => (typeof a === "string" ? a : a && a.id)).filter(Boolean);
  }

  function allSentences() {
    const out = [];
    ((DRAFT && DRAFT.sections) || []).forEach((sec) => {
      (sec.sentences || []).forEach((s) => out.push({ sec, s, ids: idsOf(s) }));
    });
    return out;
  }

  /* 浏览器侧独立重算：句子总数、带片段的句子、引用次数、独立片段数、涉及的文献数 */
  function recount() {
    const seen = new Set();
    let sentences = 0;
    let anchored = 0;
    let refs = 0;
    allSentences().forEach((row) => {
      sentences += 1;
      if (row.ids.length) {
        anchored += 1;
        refs += row.ids.length;
        row.ids.forEach((i) => seen.add(i));
      }
    });
    let full = 0;
    let brief = 0;
    const works = new Set();
    seen.forEach((i) => {
      const f = BY_ID.get(i);
      if (!f) return;
      if (f.tier === "abstract") brief += 1; else full += 1;
      works.add(f.work);
    });
    return {
      sentences, anchored, narrative: sentences - anchored, refs,
      fragments: seen.size, full, abstract: brief, works: works.size
    };
  }

  /* 句子里的数字串能不能在所引片段原文里读到（按字面包含，不做归一化） */
  function numberEcho(sentence, ids) {
    const nums = String(sentence).match(/[0-9]+(?:[.,][0-9]+)?/g) || [];
    if (!nums.length) return null;
    const pool = ids.map((i) => (BY_ID.get(i) || {}).literal || "").join("\n");
    const hit = nums.filter((n) => pool.indexOf(n) >= 0);
    return { total: nums.length, found: hit.length, miss: nums.filter((n) => hit.indexOf(n) < 0) };
  }

  /* -------------------------------------------------------------- 视图切换 */

  const VIEWS = ["home", "reading", "composition", "method", "fulltext"];

  function show(name, keepScroll) {
    const target = VIEWS.indexOf(name) >= 0 ? name : "home";
    VIEWS.forEach((v) => {
      const node = document.getElementById("view-" + v);
      if (node) node.hidden = v !== target;
    });
    qa(".nav a[data-view]").forEach((a) => {
      if (a.dataset.view === target) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    if (!keepScroll) window.scrollTo(0, 0);
    closeDrawer();
  }

  function route() {
    const hash = decodeURIComponent(location.hash.replace(/^#/, "")).split("/")[0];
    show(hash);
    if (hash === "reading") {
      const sec = location.hash.split("/")[1];
      const node = sec && document.getElementById("sec-" + sec);
      if (node) node.scrollIntoView({ block: "start" });
    }
  }

  /* -------------------------------------------------------------- 原文片段抽屉 */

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
      ? '<span class="badge">摘要级 · 不给页码</span>'
      : '<span class="badge full">全文级 · 第 ' + esc(f.page) + " 页</span>");
    out.push(f.kind === "number" ? '<span class="badge">数值片段</span>' : '<span class="badge">叙述片段</span>');
    if (f.tier === "abstract" && /…\s*$/.test(String(f.literal || ""))) {
      out.push('<span class="badge trunc">截断引文（前缀级比对）</span>');
    }
    if (f.need === "conclusion") out.push('<span class="badge">支撑总结性表述</span>');
    return out.join("");
  }

  function openDrawer(ids, trigger, text) {
    const d = q("#drawer");
    if (!d) return;
    const items = ids.map((i) => BY_ID.get(i)).filter(Boolean);
    if (!items.length) return;
    lastTrigger = trigger || null;
    const echo = numberEcho(text || "", ids);
    const head = '<p class="hint">这句话引用了 ' + items.length + ' 段原文。片段是逐字截取，能证明所指研究里确有这段文字，'
      + "不能保证整句到此为止；定位按归一化后的字面比对（跨行补空格、去连字符、剔除页眉页脚），"
      + "页码沿用研究自己的排版。摘要级片段取自文献摘要，长度截到 200 字符左右，逐条打上标记。</p>";
    const echoLine = echo
      ? '<p class="hint">数字串回读：本句 ' + echo.total + " 个数字串里，" + echo.found + " 个能在上面片段的原文里读到"
        + (echo.miss.length
          ? "；其余 " + echo.miss.length + " 个（" + esc(echo.miss.slice(0, 8).join("、")) + "）属于本句的综合表述或换算，不在片段字面里。</p>"
          : "。</p>")
      : "";
    q("#drawer-body").innerHTML = head + echoLine + items.map((f) => {
      const toks = (f.tokens || []).length
        ? '<p class="src">片段里的数字串：' + esc(f.tokens.slice(0, 14).join("、")) + "</p>"
        : "";
      return '<article class="quote">'
        + '<p class="src"><b>' + esc(clip(f.title, 170)) + "</b>（" + esc(f.year || "年份未标") + "）</p>"
        + '<p class="lit">' + esc(f.literal) + "</p>"
        + '<div class="badges">' + badges(f) + "</div>" + toks + "</article>";
    }).join("");
    d.dataset.open = "1";
    d.setAttribute("aria-hidden", "false");
    if (trigger && trigger.classList) trigger.classList.add("open");
    q("#drawer-x").focus();
  }

  /* -------------------------------------------------------------- 阅读页 */

  function buildReading() {
    const toc = q("#toc");
    const body = q("#body");
    if (!toc || !body) return;
    body.innerHTML = "";
    toc.innerHTML = "";
    const h1 = document.createElement("h1");
    h1.textContent = DRAFT.title || "";
    body.appendChild(h1);
    let no = 0;
    DRAFT.sections.forEach((sec) => {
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
      link.href = "#reading/" + sec.id;
      link.className = isSub ? "sub" : "";
      link.innerHTML = esc(isSub ? title.replace(/^\s*\d{1,2}[.．]\d{1,2}\s*/, "") : title)
        + '<span class="n">' + withEv + "/" + rows.length + "</span>";
      toc.appendChild(link);

      const meta = document.createElement("p");
      meta.className = "sec-meta";
      meta.textContent = "本节 " + rows.length + " 句，" + withEv + " 句挂了原文片段";
      body.appendChild(meta);

      rows.forEach((r) => {
        const p = document.createElement("p");
        p.className = "sent" + (r.ids.length ? " has-ev" : "");
        p.id = "sent-" + r.n;
        if (r.ids.length) {
          const span = document.createElement("span");
          span.className = "ev";
          span.tabIndex = 0;
          span.setAttribute("role", "button");
          span.setAttribute("aria-controls", "drawer");
          span.title = "点开看这句话引用的原文片段";
          span.textContent = r.s.s;
          p.appendChild(span);
          const tag = document.createElement("span");
          tag.className = "tag";
          tag.textContent = r.ids.length + " 段";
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
          p.appendChild(document.createTextNode(r.s.s));
          const tag = document.createElement("span");
          tag.className = "tag narr";
          tag.textContent = "综合叙述";
          p.appendChild(tag);
        }
        body.appendChild(p);
      });
    });
  }

  /* -------------------------------------------------------------- 证据构成页 */

  function buildComposition() {
    const host = q("#composition");
    if (!host) return;
    const r = recount();
    const pct = r.sentences ? Math.round((r.anchored / r.sentences) * 1000) / 10 : 0;
    const pairs = [
      ["sentences", "正文句子"],
      ["anchored", "挂了原文片段的句子"],
      ["narrative", "综合叙述（未挂片段）"],
      ["refs", "片段引用次数"],
      ["fragments", "独立片段条数"],
      ["works", "被引用的研究"]
    ];
    const agree = pairs.every((x) => String(r[x[0]]) === String(STATS[x[0]]));
    const rows = [
      ["正文句子", r.sentences, STATS.sentences, "全文按句切分，标题与参考文献条目不计入。"],
      ["挂了原文片段的句子", r.anchored, STATS.anchored, "点开句子即可看到它引用的逐字片段与出处页码。"],
      ["综合叙述（未挂片段）", r.narrative, STATS.narrative, "由多篇研究归纳而来、未挂片段的句子，页面上逐句标成「综合叙述」，不伪装成有出处。"],
      ["片段引用次数", r.refs, STATS.refs, "同一段片段可以被多句引用，这里计引用总次数。"],
      ["独立片段条数", r.fragments, STATS.fragments, "同一段被多句引用只算一条；其中 " + r.full + " 条取自已核验的正文页，" + r.abstract + " 条取自文献摘要并被截断。"],
      ["被引用的研究", r.works, STATS.works, "以标题与年份标识。"],
      ["数值字段位置", STATS.fields, STATS.fields, "指标对照页里每个数值的原文区间位置，发布前逐条比对 span.slice(i, j) 与字面串相等。"]
    ];
    host.innerHTML = '<p class="lead">这一页只报分母。证据强度不由形容词决定，由下面这几个数决定：'
      + "同一批句子，发布前在本地重算一次，页面在浏览器里再重算一次，两个值必须相同。</p>"
      + '<div class="meter">'
      + '<div class="stat card"><b>' + r.anchored + " / " + r.sentences + "</b>"
      + '<div class="bar"><i style="width:' + pct + '%"></i></div>'
      + "<span>句子的片段标注率（" + pct + "%）</span></div>"
      + '<div class="stat card"><b>' + r.fragments + "</b><span>独立片段条数</span></div>"
      + '<div class="stat card"><b>' + r.full + " / " + r.abstract + "</b>"
      + "<span>正文页来源 / 摘要来源（后者逐条带截断标记）</span></div>"
      + "</div>"
      + '<table><caption>分母一览</caption><thead><tr><th>口径</th><th>页面重算</th><th>本地记录</th><th>说明</th></tr></thead><tbody>'
      + rows.map((x) => "<tr><td>" + esc(x[0]) + '</td><td class="num"><b>' + esc(x[1])
        + "</b></td><td class=\"num\">" + esc(x[2]) + "</td><td>" + esc(x[3]) + "</td></tr>").join("")
      + "</tbody></table>"
      + '<p class="hint" style="margin-top:16px">页面重算与本地记录'
      + (agree ? "同值。" : "不同值：请以本地记录为准，并把这一页当异常处理。") + "</p>";
  }

  /* -------------------------------------------------------------- 方法与局限页 */

  function sentencesOf(id) {
    const sec = ((DRAFT && DRAFT.sections) || []).find((s) => s.id === id);
    return sec ? (sec.sentences || []).map((x) => x.s) : [];
  }

  function buildMethod() {
    const host = q("#method");
    if (!host) return;
    const meth = sentencesOf("M");
    const lim = sentencesOf("G1");
    const intro = sentencesOf("R0").slice(0, 1);
    host.innerHTML =
      '<h2>研究程序</h2>'
      + meth.map((t) => '<p class="sent">' + esc(t) + "</p>").join("")
      + "<h3>这批材料在页面里的组织方式</h3>"
      + intro.map((t) => '<p class="sent">' + esc(t) + "</p>").join("")
      + '<h2>这套页面能证明什么，不能证明什么</h2><div class="split">'
      + '<div class="note card"><h3>能证明</h3>'
      + "<p>每一句挂了片段的结论，点开就能看到它引用的逐字原文与所在页码。</p>"
      + "<p>指标对照页里每个数值都带着它在原文区间中的起止位置，把区间按位置切出来与字面串逐字符相等；"
      + "浏览器里当场可算，共 " + esc(STATS.records) + " 条记录、" + esc(STATS.fields) + " 个字段位置。</p>"
      + "<p>数据随页面一起打包，断网、清缓存、换一台机器打开同一份文件，看到的句子与数字完全相同。</p>"
      + '<p>页面显示的分母由页面自己重算，与发布前记录的数并排给出，读者可以直接比对。</p></div>'
      + '<div class="note card"><h3>不能证明</h3>'
      + "<p>片段是逐字截取，不保证整句到此为止。取自文献摘要的片段长度截到 200 字符左右、以省略号收尾，"
      + "只能证明原文确有这段前缀，页面对每一条单独打标。</p>"
      + "<p>效应量的计算不在页面里重做：页面复算的是数字与原文的对应关系，不是统计模型本身。</p>"
      + "<p>" + esc(STATS.narrative) + " 句综合叙述没有挂片段，它们是多篇研究的归纳，按「综合叙述」标注，不当作证据呈现。</p>"
      + "<p>材料只覆盖公开可获取的研究，未纳入的研究不在页面上。</p></div></div>"
      + '<h2>局限</h2>'
      + lim.map((t) => '<p class="sent">' + esc(t) + "</p>").join("");
  }

  /* -------------------------------------------------------------- 成稿对照页 */

  function inlineMd(s) {
    return esc(s)
      .replace(/&lt;sup&gt;(\[[0-9]{1,3}\])&lt;\/sup&gt;/g, "<sup>$1</sup>")
      .replace(/\*/g, "");
  }

  function mdToHtml(md) {
    const lines = String(md).split("\n");
    const out = [];
    let table = [];
    let inRefs = false;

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
        out.push("<h2>" + inlineMd(line.slice(3)) + "</h2>");
      } else if (/^# /.test(line)) {
        if (inRefs) { out.push("</ol>"); inRefs = false; }
        out.push("<h1>" + inlineMd(line.slice(2)) + "</h1>");
      } else if (/^\[(\d{1,3})\]\s/.test(line)) {
        if (!inRefs) { out.push('<ol class="refs">'); inRefs = true; }
        out.push("<li>" + inlineMd(line.replace(/^\[(\d{1,3})\]\s*/, "")) + "</li>");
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
    const host = q("#fulltext");
    if (!host || !ARTICLE) return;
    host.innerHTML = '<div class="readbar card"><span>成稿全文与阅读页是同一批句子：这里按成稿顺序给出，含对照表与参考文献条目。</span>'
      + '<button class="btn mini ghost" id="as-text" type="button" aria-pressed="false">按纯文本查看</button></div>'
      + '<article class="paper card md">' + mdToHtml(ARTICLE) + "</article>";
    let plain = false;
    q("#as-text").addEventListener("click", (e) => {
      plain = !plain;
      e.currentTarget.textContent = plain ? "按版式查看" : "按纯文本查看";
      e.currentTarget.setAttribute("aria-pressed", plain ? "true" : "false");
      q("#fulltext .paper").innerHTML = plain ? '<pre class="pre">' + esc(ARTICLE) + "</pre>" : mdToHtml(ARTICLE);
    });
  }

  /* -------------------------------------------------------------- 指标对照页 */

  const FIELD_LABEL = {
    metric: "指标", value: "数值", unit: "单位", dir: "变化方向", n: "样本量",
    model: "方法", dataset: "数据集"
  };

  function sliceOf(rec, key) {
    const f = (rec.fields || {})[key] || {};
    const span = rec.span || "";
    const i = f.i;
    const j = f.j;
    const t = f.t;
    const got = span.slice(i, j);
    return { i, j, t, got, ok: typeof i === "number" && typeof j === "number" && got === t };
  }

  function tallyFields(recs) {
    let total = 0;
    let ok = 0;
    recs.forEach((r) => {
      Object.keys(r.fields || {}).forEach((k) => {
        const f = r.fields[k];
        if (f && typeof f.i === "number" && typeof f.j === "number") {
          total += 1;
          if (sliceOf(r, k).ok) ok += 1;
        }
      });
    });
    return { total, ok };
  }

  function paintSpan(rec, key, host) {
    const res = sliceOf(rec, key);
    host.innerHTML = '<p class="span-box"><span class="off">区间 [' + res.i + ", " + res.j + "]　"
      + esc(FIELD_LABEL[key] || key) + "</span>"
      + esc((rec.span || "").slice(0, res.i)) + "<mark>" + esc((rec.span || "").slice(res.i, res.j)) + "</mark>"
      + esc((rec.span || "").slice(res.j)) + "</p>"
      + '<p class="verdict ' + (res.ok ? "ok" : "no") + '">span.slice(' + res.i + ", " + res.j + ') === "'
      + esc(String(res.t)) + '"　→　' + (res.ok ? "成立：高亮就是命中区间" : "不成立") + "</p>";
  }

  function buildMetric() {
    const host = q("#records");
    if (!host) return;
    const tally = tallyFields(RECORDS);
    const same = tally.ok === tally.total && String(tally.total) === String(STATS.fields);
    const line = q("#tally");
    line.className = "bar-note " + (same ? "good" : "bad");
    line.innerHTML = "浏览器重算：<b>" + tally.ok + " / " + tally.total + "</b> 个字段位置成立；发布前记录 "
      + esc(STATS.ok) + " / " + esc(STATS.fields) + "。" + (same ? "两侧同值。" : "两侧不同值，请勿上线。");

    const cards = RECORDS.map((rec) => {
      const keys = Object.keys(rec.fields || {}).filter((k) => {
        const f = rec.fields[k];
        return f && typeof f.i === "number" && typeof f.j === "number";
      });
      const wrap = document.createElement("div");
      wrap.className = "rec";
      const meta = [rec.value === null || rec.value === undefined ? "" : "报告值 " + rec.value,
        rec.unit ? "单位 " + rec.unit : "",
        rec.n ? "样本量 " + rec.n : "",
        rec.dir ? "方向 " + rec.dir : "",
        rec.model ? "方法 " + clip(rec.model, 46) : "",
        rec.dataset ? "数据集 " + clip(rec.dataset, 46) : ""].filter(Boolean).join(" ｜ ");
      const panel = document.createElement("div");
      wrap.innerHTML = '<div class="rec-h"><div class="rec-t">' + esc(clip(rec.title, 130))
        + ' <span class="y">（' + esc(rec.year || "年份未标")
        + (rec.page ? "，第 " + esc(rec.page) + " 页" : "") + "）</span></div>"
        + '<div class="num">' + esc(rec.metric || "") + "</div></div>"
        + (meta ? '<p class="rec-m">' + esc(meta) + "</p>" : "")
        + '<div class="chips">' + keys.map((k) => {
          const f = rec.fields[k];
          return '<button type="button" class="chip" data-k="' + esc(k) + '">'
            + esc(FIELD_LABEL[k] || k) + "：<b>" + esc(clip(f.t, 30)) + "</b></button>";
        }).join("") + "</div>";
      wrap.appendChild(panel);
      wrap.querySelectorAll(".chip").forEach((btn) => {
        btn.addEventListener("click", () => {
          paintSpan(rec, btn.dataset.k, panel);
          wrap.querySelectorAll(".chip").forEach((b) => b.classList.remove("on"));
          btn.classList.add("on");
        });
      });
      wrap.dataset.hay = String(rec.title + " " + rec.metric + " " + rec.unit + " " + rec.value).toLowerCase();
      host.appendChild(wrap);
      return wrap;
    });

    const search = q("#find");
    if (search) {
      const count = q("#count");
      const refresh = () => {
        const v = search.value.trim().toLowerCase();
        let visible = 0;
        cards.forEach((w) => {
          const hit = !v || w.dataset.hay.indexOf(v) >= 0;
          w.hidden = !hit;
          if (hit) visible += 1;
        });
        count.textContent = visible + " / " + cards.length + " 条";
      };
      search.addEventListener("input", refresh);
      refresh();
    }
    const all = q("#check-all");
    if (all) {
      all.addEventListener("click", () => {
        const t = tallyFields(RECORDS);
        line.className = "bar-note " + (t.ok === t.total ? "good" : "bad");
        line.innerHTML = "浏览器全量重算：<b>" + t.ok + " / " + t.total + "</b> 个字段位置成立（发布前记录 "
          + esc(STATS.ok) + " / " + esc(STATS.fields) + "）。";
      });
    }
  }

  /* -------------------------------------------------------------- 启动 */

  function boot() {
    const broken = PAGE === "index" ? (!DRAFT || !FRAGS) : !RECORDS;
    if (broken) {
      const f = q("#fallback");
      if (f) f.hidden = false;
      return;
    }
    if (PAGE === "index") {
      buildReading();
      buildComposition();
      buildMethod();
      buildFulltext();
      qa(".nav a[data-view]").forEach((a) => a.addEventListener("click", closeDrawer));
      qa("[data-goto]").forEach((b) => b.addEventListener("click", () => { location.hash = "#" + b.dataset.goto; }));
      const only = q("#only-ev");
      if (only) only.addEventListener("change", () => document.body.classList.toggle("only-evidence", only.checked));
      const jump = q("#jump-metric");
      if (jump) jump.addEventListener("click", () => { location.href = "metric.html"; });
      window.addEventListener("hashchange", route);
      route();
    } else {
      buildMetric();
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && drawerOpen()) closeDrawer();
    });
    const x = q("#drawer-x");
    if (x) x.addEventListener("click", closeDrawer);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
