// workflow block: diagram in mermaid syntax. {type:"workflow", title?, mermaid: "flowchart LR\n A --> B"}
// Without assets/vendor/mermaid.min.js (run scripts/vendor_fetch.py) the source is shown as code.
FYB.blocks.workflow = (b) => {
  const head = b.title ? `<div class="code-head">${FYB.esc(b.title)}</div>` : "";
  if (window.mermaid) return `${head}<pre class="mermaid" style="background:none;color:inherit">${FYB.esc(b.mermaid)}</pre>`;
  return `${head}<div class="mermaid-fallback">${FYB.blocks.code({ code: b.mermaid })}<div class="note">Diagram library missing: run <code>python3 .claude/scripts/vendor_fetch.py</code></div></div>`;
};
FYB.afterRender = FYB.afterRender || [];
FYB.afterRender.push(() => {
  if (!window.mermaid) return;
  if (!FYB._mermaidInit) { mermaid.initialize({ startOnLoad: false, securityLevel: "strict" }); FYB._mermaidInit = true; }
  mermaid.run({ querySelector: "pre.mermaid:not([data-processed])" });
});
