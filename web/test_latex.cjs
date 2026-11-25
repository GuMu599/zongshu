const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const context = vm.createContext({});
for (const file of ['vendor/marked.js', 'src/latex.js']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, file), 'utf8'), context);
}
const latex = (text) => context.ZongshuLatex(text, '综述');

test('exports a complete Chinese document with the original heading levels', () => {
  const out = latex('# 中文题目\n\n## 1 引言\n\n正文。\n\n### 1.1 证据\n\n**结论**与*限制*。');
  assert.match(out, /\\documentclass\[UTF8,fontset=fandol\]\{ctexart\}/);
  assert.match(out, /\\title\{中文题目\}/);
  assert.match(out, /\\section\*\{1 引言\}/);
  assert.match(out, /\\subsection\*\{1\.1 证据\}/);
  assert.match(out, /\\textbf\{结论\}与\\emph\{限制\}/);
  assert.ok(out.endsWith('\\end{document}\n'));
});

test('escapes TeX characters and never executes commands from article text', () => {
  const out = latex('比例 25% & x_y # A$B {C} ~ ^ \\input{private}');
  assert.ok(out.includes('25\\% \\& x\\_y \\# A\\$B \\{C\\} \\textasciitilde{} \\textasciicircum{} \\textbackslash{}input\\{private\\}'));
  assert.ok(!out.includes('\\input{private}'));
});

test('keeps paper links usable and decodes HTML entities once', () => {
  const out = latex('[论文 A &amp; B](https://example.org/paper_one?a=1&b=2#ref)');
  assert.ok(out.includes('\\href{https://example.org/paper\\_one?a=1\\&b=2\\#ref}{论文 A \\& B}'));
});

test('Greek scientific symbols render through TeX math fonts', () => {
  const out = latex('α 多样性、β 多样性和 Δ 值。');
  assert.ok(out.includes('\\ensuremath{\\alpha} 多样性、\\ensuremath{\\beta} 多样性和 \\ensuremath{\\Delta} 值。'));
});

test('exports a multipage table with escaped cells and repeated column headings', () => {
  const out = latex('| 研究 | 结果 |\n|---|---|\n| [1] | 90% & 有效 |\n| [2] | x_y |');
  assert.match(out, /\\begin\{longtable\}/);
  assert.match(out, /\\endhead/);
  assert.ok(out.includes('[1] & 90\\% \\& 有效 \\\\'));
  assert.ok(out.includes('[2] & x\\_y \\\\'));
  assert.match(out, /\\end\{longtable\}/);
});

test('preserves lists, quotes and code without permitting a raw TeX environment', () => {
  const out = latex('3. 第一项\n4. 第二项\n\n> 引用\n\n```\n\\end{document}\n```');
  assert.match(out, /\\begin\{enumerate\}/);
  assert.match(out, /\\setcounter\{enumi\}\{2\}/);
  assert.match(out, /\\begin\{quote\}/);
  assert.ok(out.includes('\\textbackslash{}end\\{document\\}'));
  assert.equal(out.match(/\\end\{document\}/g).length, 1);
});

test('reference numbers at the start of a table row cannot become TeX row spacing', () => {
  const out = latex('| 研究 | 年份 |\n|---|---|\n| [33] | 2026 |\n| [34] | 2023 |');
  assert.ok(out.includes('[33] & 2026 \\\\[0pt]\n[34] & 2023'));
});

test('converts the published article including the complete reference list', () => {
  const source = fs.readFileSync(path.join(__dirname, '../litreview_out/dossier-主题-肠道菌群抑郁/article.md'), 'utf8');
  const out = latex(source);
  assert.ok(out.includes('\\section*{参考文献}'));
  assert.ok(out.includes('[81]'));
  assert.ok(out.includes('肠道菌群与抑郁的证据版图'));
  assert.ok(out.includes('\\end{longtable}'));
  assert.ok(!out.includes('undefined'));
});
