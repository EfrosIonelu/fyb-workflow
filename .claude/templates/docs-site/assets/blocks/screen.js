// screen block: screenshot with numbered markers.
// {type:"screen", image: "img/x.png", alt?, markers?: [{x: 0-100 (% from left), y: 0-100 (% from top), text}]}
// Entry images live in project/changelog/img/ (served as "img/<file>"), copied by docs_build.py.
FYB.blocks.screen = (b) => {
  const { esc, md } = FYB;
  const markers = b.markers || [];
  const pins = markers.map((m, i) => `<span class="pin" style="left:${+m.x}%;top:${+m.y}%">${i + 1}</span>`).join("");
  const notes = markers.length ? `<ol class="screen-notes">${markers.map((m) => `<li>${md(m.text)}</li>`).join("")}</ol>` : "";
  return `<div class="screen"><img src="${esc(b.image)}" alt="${esc(b.alt || "")}" loading="lazy">${pins}</div>${notes}`;
};
