/* 复用站点 Marked 语法树，将文章导出为可用 XeLaTeX 编译的中文源文件。 */
globalThis.ZongshuLatex = function (markdown, fallbackTitle) {
  "use strict";
  const entities = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: "\u00a0" };
  const decode = (text) => String(text || "").replace(/&(#x[\da-f]+|#\d+|amp|lt|gt|quot|apos|nbsp);/gi, (match, entity) => {
    if (entity[0] !== "#") return entities[entity.toLowerCase()] || match;
    const value = entity[1].toLowerCase() === "x" ? parseInt(entity.slice(2), 16) : Number(entity.slice(1));
    return value > 0 && value <= 0x10ffff ? String.fromCodePoint(value) : match;
  });
  const escapes = { "\\": "\\textbackslash{}", "{": "\\{", "}": "\\}", "$": "\\$", "&": "\\&", "#": "\\#",
    "%": "\\%", "_": "\\_", "^": "\\textasciicircum{}", "~": "\\textasciitilde{}" };
  // 默认西文字体不覆盖希腊字母，科学符号交给 TeX 数学字体绘制，避免静默丢字。
  const greek = { α: "alpha", β: "beta", γ: "gamma", δ: "delta", ε: "varepsilon", ζ: "zeta", η: "eta", θ: "theta",
    ι: "iota", κ: "kappa", λ: "lambda", μ: "mu", ν: "nu", ξ: "xi", ο: "mathrm{o}", π: "pi", ρ: "rho", ς: "varsigma",
    σ: "sigma", τ: "tau", υ: "upsilon", φ: "varphi", χ: "chi", ψ: "psi", ω: "omega", ϵ: "epsilon", ϑ: "vartheta", ϕ: "phi",
    Α: "mathrm{A}", Β: "mathrm{B}", Γ: "Gamma", Δ: "Delta", Ε: "mathrm{E}", Ζ: "mathrm{Z}", Η: "mathrm{H}", Θ: "Theta",
    Ι: "mathrm{I}", Κ: "mathrm{K}", Λ: "Lambda", Μ: "mathrm{M}", Ν: "mathrm{N}", Ξ: "Xi", Ο: "mathrm{O}", Π: "Pi",
    Ρ: "mathrm{P}", Σ: "Sigma", Τ: "mathrm{T}", Υ: "Upsilon", Φ: "Phi", Χ: "mathrm{X}", Ψ: "Psi", Ω: "Omega" };
  const escapeSyntax = (text) => String(text || "").replace(/[\\{}$&#%_^~]/g, (char) => escapes[char]);
  const escape = (text) => escapeSyntax(text)
    .replace(/[Α-Ωα-ωϵϑϕ]/g, (char) => greek[char] ? "\\ensuremath{\\" + greek[char] + "}" : char);
  const plainHtml = (text) => decode(String(text || "").replace(/<br\s*\/?\s*>/gi, "\n").replace(/<[^>]*>/g, ""));

  function inline(tokens) {
    return (tokens || []).map((token) => {
      const content = () => token.tokens ? inline(token.tokens) : escape(decode(token.text));
      switch (token.type) {
        case "strong": return "\\textbf{" + content() + "}";
        case "em": return "\\emph{" + content() + "}";
        case "del": return "\\sout{" + content() + "}";
        case "codespan": return "\\texttt{" + escape(token.text) + "}";
        case "link":
        case "image": {
          const label = content();
          return /^(https?:|mailto:)/i.test(token.href || "") ? "\\href{" + escapeSyntax(decode(token.href)) + "}{" + label + "}" : label;
        }
        case "br": return "\\\\{}\n";
        case "html": return escape(plainHtml(token.text));
        default: return content();
      }
    }).join("");
  }

  function table(token) {
    const count = token.header.length;
    const columns = token.header.map((_cell, index) => {
      const align = token.align[index] === "center" ? "\\centering" : token.align[index] === "right" ? "\\raggedleft" : "\\raggedright";
      return ">{" + align + "\\arraybackslash}p{\\dimexpr(\\linewidth-" + (count * 2) + "\\tabcolsep)/" + count + "\\relax}";
    }).join("");
    // 显式终止行距参数，避免下一行的 [文献编号] 被当成可选行距。
    const row = (cells) => cells.map((cell) => inline(cell.tokens)).join(" & ") + " \\\\[0pt]\n";
    const head = row(token.header);
    return "\\begin{longtable}{" + columns + "}\n\\toprule\n" + head
      + "\\midrule\n\\endfirsthead\n\\toprule\n" + head + "\\midrule\n\\endhead\n"
      + token.rows.map(row).join("") + "\\bottomrule\n\\end{longtable}\n\n";
  }

  function blocks(tokens, listDepth) {
    return tokens.map((token) => {
      switch (token.type) {
        case "space": return "";
        case "heading": {
          const command = ["section", "section", "section", "subsection", "subsubsection", "paragraph", "subparagraph"][token.depth];
          return "\\" + command + "*{" + inline(token.tokens) + "}\n\n";
        }
        case "paragraph":
        case "text": return (token.tokens ? inline(token.tokens) : escape(decode(token.text))) + "\n\n";
        case "blockquote": return "\\begin{quote}\n" + blocks(token.tokens, listDepth) + "\\end{quote}\n\n";
        case "list": {
          const environment = token.ordered ? "enumerate" : "itemize";
          const depth = (listDepth || 0) + (token.ordered ? 1 : 0);
          const counter = ["", "enumi", "enumii", "enumiii", "enumiv"][depth];
          const start = token.ordered && token.start > 1 && counter ? "\\setcounter{" + counter + "}{" + (token.start - 1) + "}\n" : "";
          const items = token.items.map((item) => "\\item " + (item.task ? (item.checked ? "[x] " : "[ ] ") : "") + blocks(item.tokens, depth)).join("");
          return "\\begin{" + environment + "}\n" + start + items + "\\end{" + environment + "}\n\n";
        }
        case "table": return table(token);
        case "code": return "\\begin{quote}\\ttfamily\\raggedright\n" + token.text.split("\n").map((line) => "\\strut " + escape(line)).join("\\\\{}\n") + "\n\\end{quote}\n\n";
        case "hr": return "\\par\\noindent\\rule{\\linewidth}{0.4pt}\\par\n\n";
        case "html": return escape(plainHtml(token.text)) + "\n\n";
        default: return escape(decode(token.text || token.raw)) + "\n\n";
      }
    }).join("");
  }

  const tokens = globalThis.marked.lexer(String(markdown || ""));
  const first = tokens.findIndex((token) => token.type !== "space");
  let title = escape(fallbackTitle || "综述");
  if (first >= 0 && tokens[first].type === "heading" && tokens[first].depth === 1) {
    title = inline(tokens[first].tokens);
    tokens.splice(first, 1);
  }
  return "% !TeX program = xelatex\n"
    + "\\documentclass[UTF8,fontset=fandol]{ctexart}\n"
    + "\\usepackage[a4paper,margin=2.5cm]{geometry}\n"
    + "\\usepackage{longtable,booktabs,array}\n"
    + "\\usepackage[normalem]{ulem}\n"
    + "\\usepackage[unicode,hidelinks]{hyperref}\n"
    + "\\setlength{\\emergencystretch}{3em}\n"
    + "\\title{" + title + "}\n\\author{}\n\\date{}\n"
    + "\\begin{document}\n\\maketitle\n\n" + blocks(tokens, 0) + "\\end{document}\n";
};
