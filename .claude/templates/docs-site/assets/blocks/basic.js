// Block registry + basic blocks: text, list, table, callout, steps, code.
// A block file registers renderers: FYB.blocks[type] = (block) => HTMLElement | string (HTML).
window.FYB = window.FYB || { blocks: {} };

FYB.esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

// inline markdown: **bold**, `code`, [label](url)
FYB.md = (s) => FYB.esc(s)
  .replace(/`([^`]+)`/g, "<code>$1</code>")
  .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
  .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, label, href) =>
    /^(https?:|#|\.|\/)/.test(href) ? `<a href="${href}" target="_blank" rel="noopener">${label}</a>` : m);

FYB.blocks.text = (b) => `<p>${FYB.md(b.text)}</p>`;

FYB.blocks.list = (b) => {
  const tag = b.ordered ? "ol" : "ul";
  return `<${tag}>${(b.items || []).map((i) => `<li>${FYB.md(i)}</li>`).join("")}</${tag}>`;
};

FYB.blocks.table = (b) => `<table>
  <thead><tr>${(b.columns || []).map((c) => `<th>${FYB.md(c)}</th>`).join("")}</tr></thead>
  <tbody>${(b.rows || []).map((r) => `<tr>${r.map((c) => `<td>${FYB.md(c)}</td>`).join("")}</tr>`).join("")}</tbody>
</table>`;

// variant: info | tip | warning | danger
FYB.blocks.callout = (b) => `<div class="callout ${FYB.esc(b.variant || "info")}">${FYB.md(b.text)}</div>`;

// items: ["text"] or [{title, text}]
FYB.blocks.steps = (b) => `<ol class="steps">${(b.items || []).map((i) => typeof i === "string"
  ? `<li>${FYB.md(i)}</li>`
  : `<li><div class="title">${FYB.md(i.title)}</div>${i.text ? `<div>${FYB.md(i.text)}</div>` : ""}</li>`).join("")}</ol>`;

FYB.blocks.code = (b) => `${b.title || b.language ? `<div class="code-head">${FYB.esc(b.title || b.language)}</div>` : ""}<pre><code>${FYB.esc(b.code)}</code></pre>`;
