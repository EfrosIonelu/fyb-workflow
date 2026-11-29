// json block: collapsible JSON tree. {type:"json", title?, data: <any>, open?: depth (default 2)}
(function () {
  const { esc } = DOCS;
  function scalar(v) {
    if (v === null) return `<span class="b">null</span>`;
    if (typeof v === "string") return `<span class="s">"${esc(v)}"</span>`;
    if (typeof v === "number") return `<span class="n">${v}</span>`;
    if (typeof v === "boolean") return `<span class="b">${v}</span>`;
    return esc(String(v));
  }
  function node(v, key, depth, openDepth, last) {
    const k = key !== undefined ? `<span class="k">${esc(JSON.stringify(key))}</span>: ` : "";
    const comma = last ? "" : ",";
    if (v === null || typeof v !== "object") return `<div class="row">${k}${scalar(v)}${comma}</div>`;
    const isArr = Array.isArray(v);
    const entries = isArr ? v.map((x) => [undefined, x]) : Object.entries(v);
    const [o, c] = isArr ? ["[", "]"] : ["{", "}"];
    if (!entries.length) return `<div class="row">${k}${o}${c}${comma}</div>`;
    const inner = entries.map(([kk, vv], i) => node(vv, kk, depth + 1, openDepth, i === entries.length - 1)).join("");
    return `<details ${depth < openDepth ? "open" : ""}><summary>${k}${o} <span class="count">${entries.length} ${isArr ? "items" : "keys"}</span></summary>${inner}<div>${c}${comma}</div></details>`;
  }
  DOCS.json = (data, openDepth = 2) => `<div class="json">${node(data, undefined, 0, openDepth, true)}</div>`;
  DOCS.blocks.json = (b) => `${b.title ? `<div class="code-head">${esc(b.title)}</div>` : ""}${DOCS.json(b.data, b.open ?? 2)}`;
})();
