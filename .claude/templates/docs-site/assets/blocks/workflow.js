// workflow block: diagram in mermaid syntax. {type:"workflow", title?, mermaid: "flowchart LR\n A --> B"}
// Without assets/vendor/mermaid.min.js (run scripts/docs/vendor_fetch.py) the source is shown as code.
DOCS.blocks.workflow = (b) => {
  const head = b.title ? `<div class="code-head">${DOCS.esc(b.title)}</div>` : "";
  if (window.mermaid) return `${head}<pre class="mermaid" style="background:none;color:inherit">${DOCS.esc(b.mermaid)}</pre>`;
  return `${head}<div class="mermaid-fallback">${DOCS.blocks.code({ code: b.mermaid })}<div class="note">Diagram library missing: run <code>python3 .claude/scripts/docs/vendor_fetch.py</code></div></div>`;
};
DOCS.afterRender = DOCS.afterRender || [];
DOCS.afterRender.push(() => {
  if (!window.mermaid) return;
  if (!DOCS._mermaidInit) { mermaid.initialize({ startOnLoad: false, securityLevel: "strict" }); DOCS._mermaidInit = true; }
  mermaid.run({ querySelector: "pre.mermaid:not([data-processed])" });
});
