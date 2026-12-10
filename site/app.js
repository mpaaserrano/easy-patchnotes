(() => {
  const P = window.PATCH;
  const ARROW = '<svg viewBox="0 0 12 16" aria-hidden="true"><path d="M6 .5 11.5 8H8v7.5H4V8H.5z"/></svg>';
  const MIX = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 1 8 5.6H5.8V15H3.2V5.6H1zM11.5 15 8 10.4h2.2V1h2.6v9.4H15z"/></svg>';
  // rating code -> [category, css class, glyph html, label]
  const R = {
    "++": ["up", "r-p2", ARROW + ARROW, "Big buff"],
    "+": ["up", "r-p1", ARROW, "Buff"],
    "~": ["mixed", "r-mx", MIX, "Mixed / sidegrade / rework"],
    "-": ["down", "r-m1", ARROW, "Nerf"],
    "--": ["down", "r-m2", ARROW + ARROW, "Big nerf"],
    "new": ["new", null, '<span class="pill new">NEW</span>', "New"],
    "x": ["x", null, '<span class="pill x">REMOVED</span>', "Removed"],
    "": ["info", "r-nt", "·", "Neutral / info"],
  };
  const info = (r) => R[r] || R[""];
  const cat = (r) => info(r)[0];
  const rating = (r) => {
    const [, cls, html, label] = info(r);
    return cls ? `<span class="r ${cls}" title="${label}">${html}</span>` : `<span title="${label}">${html}</span>`;
  };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const strip = (s) => String(s).replace(/<[^>]+>/g, "");
  const $ = (s, el = document) => el.querySelector(s);

  // chips + legend glyphs
  document.querySelectorAll(".chips .r").forEach((el) => {
    const code = { "r-p1": "+", "r-m1": "-", "r-mx": "~" }[[...el.classList].find((c) => c.startsWith("r-"))];
    el.innerHTML = info(code)[2];
  });
  $("#legend").innerHTML = ["++", "+", "~", "-", "--", "new", "x"]
    .map((r) => `<span>${rating(r)} ${info(r)[3]}</span>`).join("") +
    `<span class="numkey">Numbers: <span class="n up">better</span> <span class="n dn">worse</span> <span class="n ch">changed</span> <span class="n old">old value</span></span>`;

  // TL;DR
  $("#tldr-list").innerHTML = P.tldr.map(([r, t]) => `<li><div class="rc">${rating(r)}</div><div>${t}</div></li>`).join("");

  // ---------------------------------------------------------------- render
  const initials = (n) => n.replace(/^The /, "").split(/[\s'-]+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
  const icon = (e, cls = "ico") => {
    if (e.img) return `<div class="${cls}"><img src="${e.img}" alt="" loading="lazy"></div>`;
    if (!e.kind) return "";
    return `<div class="${cls} ph ${e.kind}">${esc(initials(e.name || e.title || "?"))}</div>`;
  };
  const orig = (e) =>
    `<details><summary>original notes</summary><div class="orig">${e.text.map((t) => `<p>${esc(t)}</p>`).join("")}</div></details>`;
  const upd = (e) => (e.upd ? `<span class="pill upd" title="Changed in the ${e.upd} patch-note update">${e.upd}</span>` : "");
  const wiki = (e) => (e.wiki ? `<a class="wk" href="${e.wiki}" target="_blank" rel="noopener">${e.wikiname || "wiki"} ↗</a>` : "");

  // ---- ascendancy trees (transcribed from the official reveal images)
  const skillBlock = (k) => `
    <div class="gskill">
      <div class="gs-hd">${k.img ? `<div class="ico sm"><img src="${k.img}" alt="" loading="lazy"></div>` : `<div class="ico sm ph skill">${esc(initials(k.name))}</div>`}
        <div><div class="gs-name">${k.link ? `<a href="${k.link}" target="_blank" rel="noopener">${esc(k.name)}</a>` : esc(k.name)}</div>
        <div class="gs-type">${esc(k.type)}${k.tags ? ` · <span>${esc(k.tags)}</span>` : ""}</div></div></div>
      ${k.info.length ? `<div class="gs-info">${k.info.map(esc).join(" · ")}</div>` : ""}
      ${k.desc ? `<p class="gs-desc">${esc(k.desc)}</p>` : ""}
      ${k.sub ? `<div class="gs-sub">${esc(k.sub)}</div>` : ""}
      <ul class="gs-mods">${k.mods.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>
      ${k.quality ? `<div class="gs-q">Quality: ${esc(k.quality)}</div>` : ""}
    </div>`;
  const ascNode = (n) => {
    const grants = (n.skills || []).filter((k) => k.img);
    return `<div class="anode">
      <div class="an-hd">${grants.slice(0, 3).map((k) => `<img class="an-ico" src="${k.img}" alt="" title="${esc(k.name)}">`).join("")}<h5>${esc(n.name)}</h5></div>
      <p class="an-s">${n.s}</p>
      <details><summary>node text${n.skills ? " & skills" : ""}</summary><div class="orig">
        ${n.text.map((t) => `<p class="mod">${esc(t)}</p>`).join("")}
        ${n.choices ? `<ol class="choices">${n.choices.map((c) => `<li>${esc(c)}</li>`).join("")}</ol>` : ""}
        ${(n.keywords || []).map((kw) => `<div class="kw"><b>${esc(kw.name)}</b>${kw.text.map((t) => `<p>${esc(t)}</p>`).join("")}</div>`).join("")}
        ${(n.skills || []).map(skillBlock).join("")}
      </div></details>
    </div>`;
  };
  const ascCard = (e) => `
    <article class="card entry asc noicon" data-c="new" id="e-${e.id}">
      <div class="rc">${rating(e.r)}</div>
      <div class="bd">
        <div class="hd"><h4>${e.title}</h4><span class="wk">${e.asc.notables || e.asc.nodes.length} notable nodes</span></div>
        <p class="s">${e.s}</p>
        ${e.asc.images.length ? `<div class="asc-imgs">${e.asc.images.map((im, i) =>
          `<a href="${im}.jpg" target="_blank" rel="noopener" title="Open full-size tree (part ${i + 1})"><img src="${im}-thumb.jpg" alt="${esc(e.asc.name)} tree part ${i + 1}" loading="lazy"><span>Full tree · part ${i + 1} ↗</span></a>`).join("")}</div>` : ""}
        <div class="asc-nodes">${e.asc.nodes.map(ascNode).join("")}</div>
      </div>
    </article>`;

  const card = (e) => e.asc ? ascCard(e) : `
    <article class="card entry${e.kind ? "" : " noicon"}" data-c="${cat(e.r)}" id="e-${e.id}">
      <div class="rc">${rating(e.r)}</div>
      ${e.kind ? icon(e) : ""}
      <div class="bd">
        <div class="hd"><h4 class="${e.kind || ""}">${e.title || esc(e.name)}</h4>${upd(e)}${wiki(e)}</div>
        ${e.s ? `<p class="s">${e.s}</p>` : ""}
        ${orig(e)}
      </div>
    </article>`;

  const row = (e) => {
    let parts = e.text.map(esc);
    let lead = "";
    if (e.rh) {
      parts = e.rh.slice();
      if (e.rowname) lead = `<b class="${e.kind || ""}">${esc(e.name)}:</b> `;
    } else if (e.name) {
      const pre = esc(e.name) + ":";
      if (parts[0].startsWith(pre)) parts[0] = parts[0].slice(pre.length).trim();
      lead = `<b class="${e.kind || ""}">${esc(e.name)}:</b> `;
    }
    if (e.upd) lead += `${upd(e)} `;
    const ico = e.kind && e.name ? icon(e, "ico sm") : "";
    return `<div class="row entry${ico ? " hasico" : ""}" data-c="${cat(e.r)}" id="e-${e.id}"><div class="rc">${rating(e.r)}</div>
      ${ico}<div>${parts.map((t, i) => `<p>${i === 0 ? lead : ""}${t}</p>`).join("")}</div></div>`;
  };

  const tile = (e) =>
    `<a class="tile entry${e.r === "x" ? " gone" : ""}" data-c="${cat(e.r)}" id="e-${e.id}" ${e.wiki ? `href="${e.wiki}" target="_blank" rel="noopener"` : ""} title="${esc(e.name)}">
      ${icon(e)}<span class="nm ${e.kind || ""}">${esc(e.name)}${e.upd ? ` ${upd(e)}` : ""}</span></a>`;

  const display = (e) => (e.tile || e.gone ? "tile" : e.s || e.title ? "card" : "row");
  const WRAP = { tile: "tiles", card: "list", row: "rows" };
  const RENDER = { tile, card, row };

  const counts = (entries) => {
    const c = { up: 0, down: 0, mixed: 0, new: 0, x: 0, info: 0 };
    entries.forEach((e) => c[cat(e.r)]++);
    return c;
  };
  const mbar = (c) => {
    const t = c.up + c.down + c.mixed;
    if (!t) return "";
    const w = (n) => ((n / t) * 100).toFixed(1) + "%";
    return `<span class="mbar" title="${c.up} buffs · ${c.mixed} mixed · ${c.down} nerfs">
      <i style="width:${w(c.up)};background:var(--up)"></i><i style="width:${w(c.mixed)};background:var(--mixed)"></i><i style="width:${w(c.down)};background:var(--down)"></i></span>`;
  };
  const tally = (c) =>
    [c.up && `<i class="u">▲${c.up}</i>`, c.down && `<i class="d">▼${c.down}</i>`, c.new && `<i>+${c.new} new</i>`, c.x && `<i>${c.x} removed</i>`]
      .filter(Boolean).join(" ");

  let html = "";
  const navGroups = [];
  const board = [];
  for (const s of P.sections) {
    // removed things without a summary go to their own tile group at the end
    const gone = s.entries.filter((e) => e.r === "x" && !e.s && e.name);
    if (gone.length >= 3) {
      s.entries = s.entries.filter((e) => !gone.includes(e)).concat(gone.map((e) => ({ ...e, gone: true, group: "Removed" })));
    }
    const c = counts(s.entries);
    s.c = c;
    let g = navGroups.find((n) => n.name === s.nav);
    if (!g) navGroups.push((g = { name: s.nav, secs: [] }));
    g.secs.push(s);
    if (c.up + c.down + c.mixed >= 6) board.push(s);

    html += `<section class="sec" id="${s.id}"><div class="sec-head"><h2>${esc(s.title)}</h2>
      <span class="navtag">${esc(s.nav)}</span><span class="bar">${tally(c)} ${mbar(c)}</span></div>
      ${s.intro ? `<p class="intro">${s.intro}</p>` : ""}`;
    // group -> blocks of same display type
    let curGroup, curType, open = false, groupOpen = false;
    for (const e of s.entries) {
      const t = display(e);
      if (e.group !== curGroup || !groupOpen) {
        if (open) html += "</div>";
        if (groupOpen) html += "</div>";
        html += `<div class="gw">${e.group && s.entries.some((x) => x.group !== e.group) || (e.group && s.id === "asc") ? `<h3 class="grp">${esc(e.group)}</h3>` : ""}`;
        groupOpen = true; open = false; curGroup = e.group; curType = null;
      }
      if (t !== curType) {
        if (open) html += "</div>";
        html += `<div class="${WRAP[t]}">`;
        open = true; curType = t;
      }
      html += RENDER[t](e);
    }
    if (open) html += "</div>";
    if (groupOpen) html += "</div>";
    html += "</section>";
  }
  $("#sections").innerHTML = html;

  // sidebar
  $("#side").innerHTML =
    `<a href="#tldr" data-s="tldr"><span class="nm">TL;DR</span></a>` +
    navGroups.map((g) => `<h5>${esc(g.name)}</h5>` + g.secs.map((s) =>
      `<a href="#${s.id}" data-s="${s.id}"><span class="nm">${esc(s.title)}</span><span class="ct">${
        [s.c.up && `<i class="u">▲${s.c.up}</i>`, s.c.down && `<i class="d">▼${s.c.down}</i>`].filter(Boolean).join(" ") || ""}</span></a>`).join("")).join("");

  // balance board
  $("#board").innerHTML = `<h3 class="grp" style="grid-column:1/-1;margin:6px 0 0">Balance at a glance: buffs vs nerfs by section</h3>` +
    board.map((s) => `<a href="#${s.id}"><div class="t">${esc(s.title)}<span>▲${s.c.up} ⇅${s.c.mixed} ▼${s.c.down}</span></div>${mbar(s.c)}</a>`).join("");

  // ---------------------------------------------------------------- filtering
  const all = [];
  for (const s of P.sections) {
    for (const e of s.entries) {
      const el = document.getElementById("e-" + e.id);
      const hay = [e.name, e.title && strip(e.title), e.s && strip(e.s), e.group, ...e.text, e.asc && strip(JSON.stringify(e.asc))].filter(Boolean).join(" ").toLowerCase();
      all.push({ el, c: cat(e.r), hay, upd: e.upd || "" });
    }
  }
  let filter = "all";
  const apply = () => {
    const terms = $("#q").value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const it of all) {
      const ok = (filter === "all" || (filter.startsWith("upd:") ? it.upd === filter.slice(4) : it.c === filter)) && terms.every((t) => it.hay.includes(t));
      it.el.hidden = !ok;
      if (ok) shown++;
    }
    document.querySelectorAll(".tiles, .list, .rows, .gw, #sections .sec").forEach((box) => {
      box.hidden = !box.querySelector(".entry:not([hidden])");
    });
    const filtering = filter !== "all" || terms.length;
    $("#tldr").hidden = !!filtering;
    $(".hero").hidden = !!filtering;
    document.querySelectorAll("#side a[data-s]").forEach((a) => {
      const sec = document.getElementById(a.dataset.s);
      a.classList.toggle("dim", !!(sec && sec.hidden));
    });
    $("#empty").hidden = shown > 0;
  };
  let tmr;
  $("#q").addEventListener("input", () => { clearTimeout(tmr); tmr = setTimeout(apply, 120); });
  $("#chips").addEventListener("click", (ev) => {
    const b = ev.target.closest("button");
    if (!b) return;
    filter = b.dataset.f;
    document.querySelectorAll("#chips button").forEach((x) => x.classList.toggle("on", x === b));
    apply();
  });
  $("#orig").addEventListener("change", (ev) => {
    document.querySelectorAll("#sections details").forEach((d) => (d.open = ev.target.checked));
  });

  // scroll spy
  const links = new Map([...document.querySelectorAll("#side a[data-s]")].map((a) => [a.dataset.s, a]));
  const side = $("#side");
  // Keep the active link visible by scrolling the sidebar itself only.
  // (scrollIntoView would also scroll the page, which made it jump while reading.)
  const keepVisible = (a) => {
    const sr = side.getBoundingClientRect(), ar = a.getBoundingClientRect();
    if (ar.top < sr.top || ar.bottom > sr.bottom) side.scrollTop += ar.top - sr.top - side.clientHeight / 2;
    if (ar.left < sr.left || ar.right > sr.right) side.scrollLeft += ar.left - sr.left - side.clientWidth / 2;
  };
  const spy = new IntersectionObserver((ents) => {
    for (const en of ents) {
      if (en.isIntersecting) {
        links.forEach((a) => a.classList.remove("active"));
        const a = links.get(en.target.id);
        if (a) { a.classList.add("active"); keepVisible(a); }
      }
    }
  }, { rootMargin: "-120px 0px -70% 0px" });
  document.querySelectorAll("main .sec").forEach((s) => spy.observe(s));
})();
