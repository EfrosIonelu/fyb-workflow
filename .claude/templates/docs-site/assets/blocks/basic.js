// Block registry + basic blocks: text, list, table, callout, steps, code.
// A block file registers renderers: DOCS.blocks[type] = (block) => HTMLElement | string (HTML).
window.DOCS = window.DOCS || { blocks: {} };

DOCS.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

// inline markdown: **bold**, `code`, [label](url)
DOCS.md = (s) => DOCS.esc(s)
  .replace(/`([^`]+)`/g, "<code>$1</code>")
  .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
  .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, label, href) =>
    /^(https?:|#|\.|\/)/.test(href) ? `<a href="${href}" target="_blank" rel="noopener">${label}</a>` : m);

DOCS.blocks.text = (b) => `<p>${DOCS.md(b.text)}</p>`;

DOCS.blocks.list = (b) => {
  const tag = b.ordered ? "ol" : "ul";
  return `<${tag}>${(b.items || []).map((i) => `<li>${DOCS.md(i)}</li>`).join("")}</${tag}>`;
};

DOCS.blocks.table = (b) => `<table>
  <thead><tr>${(b.columns || []).map((c) => `<th>${DOCS.md(c)}</th>`).join("")}</tr></thead>
  <tbody>${(b.rows || []).map((r) => `<tr>${r.map((c) => `<td>${DOCS.md(c)}</td>`).join("")}</tr>`).join("")}</tbody>
</table>`;

// variant: info | tip | warning | danger
DOCS.blocks.callout = (b) => `<div class="callout ${DOCS.esc(b.variant || "info")}">${DOCS.md(b.text)}</div>`;

// items: ["text"] or [{title, text}]
DOCS.blocks.steps = (b) => `<ol class="steps">${(b.items || []).map((i) => typeof i === "string"
  ? `<li>${DOCS.md(i)}</li>`
  : `<li><div class="title">${DOCS.md(i.title)}</div>${i.text ? `<div>${DOCS.md(i.text)}</div>` : ""}</li>`).join("")}</ol>`;

DOCS.blocks.code = (b) => `${b.title || b.language ? `<div class="code-head">${DOCS.esc(b.title || b.language)}</div>` : ""}<pre><code>${DOCS.esc(b.code)}</code></pre>`;
