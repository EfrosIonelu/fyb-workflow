// endpoint block: one API call.
// {type:"endpoint", method, path, description?, auth?,
//  params?: [{name, in: "path|query|header|body", type, required, description}],
//  request?: {headers?: {}, body?: <json>}, responses?: [{status, description?, body?: <json>}]}
DOCS.blocks.endpoint = (b) => {
  const { esc, md } = DOCS;
  const params = (b.params || []).length ? `<h4>Parameters</h4>${DOCS.blocks.table({
    columns: ["Name", "In", "Type", "Required", "Description"],
    rows: b.params.map((p) => [`\`${p.name}\``, p.in || "", p.type || "", p.required ? "yes" : "no", p.description || ""]),
  })}` : "";
  const req = b.request ? `<h4>Request</h4>${b.request.headers ? DOCS.blocks.code({ title: "headers", code: Object.entries(b.request.headers).map(([k, v]) => `${k}: ${v}`).join("\n") }) : ""}${b.request.body !== undefined ? DOCS.json(b.request.body) : ""}` : "";
  const res = (b.responses || []).map((r) => `<h4>Response ${esc(r.status)}${r.description ? ` · ${md(r.description)}` : ""}</h4>${r.body !== undefined ? DOCS.json(r.body) : ""}`).join("");
  return `<div class="endpoint">
    <div class="head"><span class="method ${esc(b.method)}">${esc(b.method)}</span><span class="path">${esc(b.path)}</span>${b.auth ? `<span class="tag">${esc(b.auth)}</span>` : ""}</div>
    <div class="body">${b.description ? `<p>${md(b.description)}</p>` : ""}${params}${req}${res}</div>
  </div>`;
};
