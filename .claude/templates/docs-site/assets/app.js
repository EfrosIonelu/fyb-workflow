// Tree + search + entry view. Data: window.DOCS_DATA = {generated_at, entries: [...]} from data.js (scripts/docs/build.py).
(function () {
  const { esc, md } = DOCS;
  const data = window.DOCS_DATA || { entries: [] };
  const entries = data.entries.slice().sort((a, b) => (b.date || "").localeCompare(a.date || "") || a.title.localeCompare(b.title));
  const KINDS = { frontend: "Frontend", api: "API", concept: "Concept" };
  const $tree = document.getElementById("tree"), $content = document.getElementById("content"), $search = document.getElementById("search");
  let view = localStorage.getItem("docs-view") || "kind";

  // ---- search index: plain text of every entry ----
  const plain = (v) => v == null ? "" : typeof v === "string" ? v : Array.isArray(v) ? v.map(plain).join(" ") : typeof v === "object" ? Object.entries(v).filter(([k]) => !["type", "variant", "language", "open", "ordered", "x", "y"].includes(k)).map(([, x]) => plain(x)).join(" ") : String(v);
  entries.forEach((e) => {
    e._head = [e.title, e.jira, e.kind, ...(e.tags || [])].join(" ").toLowerCase();
    e._body = [e.summary, plain(e.sections)].join(" ").toLowerCase();
  });
  const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  entries.forEach((e) => { e._head = norm(e._head); e._body = norm(e._body); });

  function search(q) {
    const terms = norm(q).split(/\s+/).filter(Boolean);
    return entries.map((e) => {
      let score = 0;
      for (const t of terms) {
        const h = e._head.includes(t), b = e._body.includes(t);
        if (!h && !b) return null;
        score += (h ? 10 : 0) + (b ? 1 : 0);
      }
      return { e, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score).map((r) => r.e);
  }
  function snippet(e, q) {
    const t = norm(q).split(/\s+/).filter(Boolean)[0] || "";
    const text = [e.summary, plain(e.sections)].join(" ");
    const i = norm(text).indexOf(t);
    if (i < 0) return esc(e.summary || "");
    const s = text.slice(Math.max(0, i - 60), i + 120);
    return (i > 60 ? "…" : "") + esc(s).replace(new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"), (m) => `<mark>${m}</mark>`) + "…";
  }

  // ---- tree ----
  function groups() {
    const g = new Map();
    for (const e of entries) {
      const key = view === "kind" ? (KINDS[e.kind] || e.kind) : (e.date || "").slice(0, 7);
      if (!g.has(key)) g.set(key, []);
      g.get(key).push(e);
    }
    return g;
  }
  function renderTree(activeId) {
    const html = [...groups()].map(([name, list]) => `<details open><summary>${esc(name)} (${list.length})</summary>${list.map((e) =>
      `<a href="#/e/${encodeURIComponent(e.id)}" class="${e.id === activeId ? "on" : ""}">${esc(e.title)}<span class="meta">${esc(e.date)} · ${esc(e.jira || "-")}${view === "date" ? " · " + esc(KINDS[e.kind] || e.kind) : ""}</span></a>`).join("")}</details>`).join("");
    $tree.innerHTML = html || `<div class="empty">No entries yet.</div>`;
  }

  // ---- content ----
  function renderBlock(b) {
    const fn = DOCS.blocks[b.type];
    return `<div class="block">${fn ? fn(b) : `<div class="callout warning">Unknown block type <code>${esc(b.type)}</code></div>`}</div>`;
  }
  function header(e) {
    return `<div><span class="badge ${esc(e.kind)}">${esc(KINDS[e.kind] || e.kind)}</span><span class="sub">${esc(e.date)}${e.jira ? ` · ${e.jira_url ? `<a href="${esc(e.jira_url)}" target="_blank" rel="noopener">${esc(e.jira)}</a>` : esc(e.jira)}` : ""}</span></div>
      <h1>${esc(e.title)}</h1>${e.summary ? `<p class="sub">${md(e.summary)}</p>` : ""}<div>${(e.tags || []).map((t) => `<span class="tag">${esc(t)}</span>`).join("")}</div>`;
  }
  function renderEntry(e) {
    $content.innerHTML = header(e) + (e.sections || []).map((s) => `<h2>${esc(s.heading)}</h2>${(s.blocks || []).map(renderBlock).join("")}`).join("");
    (DOCS.afterRender || []).forEach((f) => f());
    document.title = `${e.title} · Changelog`;
  }
  function renderHome() {
    const latest = entries.slice(0, 15);
    $content.innerHTML = `<h1>Changelog</h1><p class="sub">${entries.length} entries${data.generated_at ? ` · built ${esc(data.generated_at.slice(0, 16).replace("T", " "))}` : ""}</p>
      <ul class="results">${latest.map((e) => `<li><span class="badge ${esc(e.kind)}">${esc(KINDS[e.kind] || e.kind)}</span><a href="#/e/${encodeURIComponent(e.id)}">${esc(e.title)}</a><div class="meta">${esc(e.date)} · ${esc(e.jira || "-")} · ${esc(e.summary || "")}</div></li>`).join("")}</ul>`;
    document.title = "Changelog";
  }
  function renderResults(q) {
    const res = search(q);
    $content.innerHTML = `<h1>Search: “${esc(q)}”</h1><p class="sub">${res.length} results</p><ul class="results">${res.map((e) =>
      `<li><span class="badge ${esc(e.kind)}">${esc(KINDS[e.kind] || e.kind)}</span><a href="#/e/${encodeURIComponent(e.id)}">${esc(e.title)}</a><div class="meta">${esc(e.date)} · ${esc(e.jira || "-")}</div><div>${snippet(e, q)}</div></li>`).join("")}</ul>`;
  }

  function route() {
    const m = location.hash.match(/^#\/e\/(.+)$/);
    const e = m && entries.find((x) => x.id === decodeURIComponent(m[1]));
    renderTree(e && e.id);
    if (e) renderEntry(e); else if ($search.value.trim()) renderResults($search.value.trim()); else renderHome();
    window.scrollTo(0, 0);
  }

  $search.addEventListener("input", () => { if (location.hash) history.replaceState(null, "", location.pathname); route(); });
  document.addEventListener("keydown", (ev) => { if (ev.key === "/" && document.activeElement !== $search) { ev.preventDefault(); $search.focus(); } });
  document.querySelectorAll(".views button").forEach((btn) => {
    btn.classList.toggle("on", btn.dataset.view === view);
    btn.addEventListener("click", () => {
      view = btn.dataset.view; localStorage.setItem("docs-view", view);
      document.querySelectorAll(".views button").forEach((b) => b.classList.toggle("on", b === btn));
      route();
    });
  });
  window.addEventListener("hashchange", route);
  const q = new URLSearchParams(location.search).get("q"); // index.html?q=export → shareable search
  if (q) $search.value = q;
  route();
})();
