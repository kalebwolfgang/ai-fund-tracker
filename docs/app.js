"use strict";
/* The K7 and K8 website. Small files in data/: k7.json, k8.json (Fresh), k7_continued.json, k8_continued.json (Continuation), ranks.json (every stock with its score), moves.json (fund buys and sales), past.json (the test on the past). */
const main = document.getElementById("main"), cache = {};
const get = n => cache[n] ||= fetch(`data/${n}.json`, { cache: "no-cache" }).then(r => { if (!r.ok) throw Error(n); return r.json(); });
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const day = (d, y) => d ? `${MON[+d.slice(5, 7) - 1]} ${+d.slice(8)}${y ? ", " + d.slice(0, 4) : ""}` : "";
const num = (v, n = 1) => (Object.is(+v.toFixed(n), -0) ? 0 : v).toFixed(n).replace("-", "\u2212");
const pct = (v, n = 1) => (v.toFixed(n) > 0 ? "+" : "") + num(v, n) + "%";
const usd = v => "$" + Math.round(v).toLocaleString("en-US");
const big = v => { v = Math.abs(v); return v >= 1e9 ? `$${(v / 1e9).toFixed(1)} billion` : v >= 1e6 ? `$${Math.round(v / 1e6)} million` : v >= 1e3 ? `$${Math.round(v / 1e3)} thousand` : usd(v); };
const tone = v => v > .05 ? "up" : v < -.05 ? "down" : "";
const gap = (v, who) => Math.abs(v) < .05 ? `even with ${who}` : `${num(Math.abs(v))} ${v > 0 ? "ahead of" : "behind"} ${who}`;
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
const KEEP = /^(AMD|IBM|CME|HP|II|III|IV|AI|USA|US|TJX|KLA|NRG|ASML|TSMC|SAP|MSCI|CVS|UPS|DTE|AES|CF|MP|RTX|EQT|EOG|PPL|PG&E|BWX|CDW|ON|H)$/;
const short = n => {
  n = String(n || "").replace(/\s*\((The|Class [A-C])\)/gi, "").replace(/\s+(USD|EUR|NPV|TWD|KRW|HKD|JPY)\b.*$/i, "").replace(/[ -]+(Cl|Class)\.?\s*[A-C]\b.*$/i, "")
    .replace(/\s+(Common( Stock)?|Com|Ordinary( Shares)?|Ord|Shs|H Shares?|Adr|Ads|Sponsored.*)$/i, "").replace(/[,]?\s+(Inc|Corp|Corporation|Ltd|Limited|PLC|Co|Company|Holdings?|N\.?V|S\.?A|LLC|Pbc)\b\.?/gi, "").replace(/[\s,&-]+$/, "").trim();
  return /[a-z]/.test(n) ? n : n.replace(/[^\s-]+/g, w => KEEP.test(w) ? w : w[0] + w.slice(1).toLowerCase());
};
const PART = { climb: "Climb", research: "Research", recipe: "Recipe", votes: "Votes", jump: "Forecast jump", waiting: "Safe while tech is hot", double: "Double down" };
const seg = (name, now, opts) => `<div class="seg" role="group">${opts.map(([k, t]) => `<button type="button" data-set="${name}" data-to="${k}" aria-pressed="${k == now}">${t}</button>`).join("")}</div>`;

const pick = (name, now, label, opts) => `<select data-pick="${name}" aria-label="${label}">${opts.map(([k, t]) => `<option value="${k}" ${k == now ? "selected" : ""}>${t}</option>`).join("")}</select>`;

/* ---------- pieces ---------- */
/* One stock on a number line: its return (dot) against SPY and QQQ over the same days (ticks). */
function scale(rows) {
  const all = rows.flatMap(r => [r.ret, r.spy, r.qqq]).sort((a, b) => a - b);
  if (!all.length) return x => 50;
  const lo = Math.min(-2, all[Math.floor(all.length * .02)]), hi = Math.max(2, all[Math.ceil(all.length * .98) - 1]);
  const f = v => 2 + 96 * (Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo);
  f.out = v => v < lo || v > hi;
  return f;
}
function track(r, x) {
  const a = x(r.spy), b = x(r.ret);
  return `<span class="track ${x.out(r.ret) ? "off" : ""} ${tone(r.ret - r.spy)}" aria-hidden="true"><i class="zero" style="left:${x(0)}%"></i><i class="bar" style="left:${Math.min(a, b)}%;width:${Math.abs(a - b)}%"></i><i class="t spy" style="left:${a}%"></i><i class="t qqq" style="left:${x(r.qqq)}%"></i><i class="d" style="left:${b}%"></i></span>`;
}
const legend = `<p class="legend"><span><i class="dot"></i>the stock</span><span><i class="tick spy"></i>SPY, same days</span><span><i class="tick qqq"></i>QQQ, same days</span></p>`;
const farNote = rows => { const x = scale(rows); return rows.some(r => x.out(r.ret)) ? legend.replace("</p>", `<span><i class="far"></i>off the end of the line</span></p>`) : legend; };

function chart(el, series, { log = false, fmt = pct } = {}) {
  const W = Math.max(320, el.clientWidth || 700), H = Math.round(Math.min(300, W * .62)), L = 4, R = 44, T = 10, B = 24;
  const n = series[0].pts.length, f = v => log ? Math.log(v) : v, all = series.flatMap(s => s.pts.map(p => f(p[1])));
  let lo = Math.min(...all, log ? 0 : 0), hi = Math.max(...all, log ? 0 : 0);
  if (hi - lo < 1 && !log) { lo -= .5; hi += .5; }
  const X = i => L + (W - L - R) * (n > 1 ? i / (n - 1) : 0), Y = v => T + (H - T - B) * (1 - (f(v) - lo) / (hi - lo || 1));
  let ticks = [];
  if (log) ticks = [1, 2, 5, 10, 20, 50].filter(v => f(v) >= lo && f(v) <= hi);
  else { const s = [.5, 1, 2, 5, 10, 20, 50].find(s => (hi - lo) / s <= 5) || 100; for (let v = Math.ceil(lo / s) * s; v <= hi + 1e-9; v += s) ticks.push(+v.toFixed(4)); }
  const at = [...new Set([0, Math.round((n - 1) / 2), n - 1])], label = d => log ? d.slice(0, 4) : day(d);
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(series.map(s => `${s.name} ${fmt(s.pts[n - 1][1])}`).join(", "))}">
    ${ticks.map(v => `<line class="${!log && v === 0 ? "zero" : "grid"}" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${W - R + 6}" y="${Y(v) + 4}">${log ? "$" + v : num(v, v % 1 ? 1 : 0) + "%"}</text>`).join("")}
    ${at.map((i, k) => `<text x="${X(i)}" y="${H - 5}" text-anchor="${k === 0 ? "start" : k === at.length - 1 ? "end" : "middle"}">${label(series[0].pts[i][0])}</text>`).join("")}
    ${series.slice().reverse().map(s => `<path class="${s.key}" d="M${s.pts.map((p, i) => `${X(i).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join("L")}"/>`).join("")}
    <line class="zero cross" y1="${T}" y2="${H - B}" visibility="hidden"/></svg><div class="tip" hidden></div>`;
  const tip = el.querySelector(".tip"), cross = el.querySelector(".cross");
  const move = e => {
    const box = el.getBoundingClientRect(), i = Math.max(0, Math.min(n - 1, Math.round(((e.clientX - box.left) / box.width * W - L) / (W - L - R) * (n - 1))));
    cross.setAttribute("x1", X(i)); cross.setAttribute("x2", X(i)); cross.setAttribute("visibility", "visible");
    tip.hidden = false;
    tip.innerHTML = `${day(series[0].pts[i][0], 1)}<br>` + series.map(s => `<i class="${s.key}"></i>${s.name} <b>${fmt(s.pts[i][1])}</b>`).join("<br>");
    const x = X(i) / W * box.width;
    tip.style.left = x > box.width / 2 ? Math.max(0, x - tip.offsetWidth - 10) + "px" : x + 10 + "px";
  };
  el.onpointermove = el.onpointerdown = move;
  el.onpointerleave = () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); };
}

const parts = p => Object.keys(p).filter(k => PART[k]).map(k => PART[k]).join(", ");
function moveRow(m, x, showName = true) {
  const v = m.sold ? `${day(m.bought)} to ${day(m.sold)}` : `${m.took ? "taken over" : "bought"} ${day(m.bought)}`;
  return `<li><div class="row"><span class="who">${showName ? `<b>${esc(m.t)}</b><span class="name">${esc(short(m.n))}</span>` : v}</span><span class="num ${tone(m.ret)}">${pct(m.ret)}</span>
    <span class="sub">${showName ? v + ", " : ""}${PART[m.part]}, ${usd(m.usd)}</span><span class="sub r"></span>
    ${track(m, x)}<span class="sub">${gap(m.ret - m.spy, "SPY")}, ${gap(m.ret - m.qqq, "QQQ")}</span></div></li>`;
}

/* ---------- fund moves added up per stock ---------- */
const UI = { days: 5, who: "picked", by: "stocks", find: "", mine: false, open: null, fund: "", which: "all", part: "", sort: "new", ver: "k8", acc: "fresh", gaps: false, many: 40, held: false, side: "buy", why: "", stock: "", show: "all" };
function tally(m, { days = UI.days, who = UI.who } = {}) {
  const all = [...new Set(m.moves.map(x => x[0]))].sort(), from = all[Math.max(0, all.length - days)], out = {};
  for (const [d, f, k, s, w, u] of m.moves) {
    if (d < from || (who === "picked" && !m.funds[f][2])) continue;
    const o = out[s] ||= { id: s, t: m.stocks[s][0].split(" ")[0], n: m.stocks[s][1], buy: new Set(), sell: new Set(), net: 0, list: [] };
    (k < 2 ? o.buy : o.sell).add(f);
    o.net += (k < 2 ? 1 : -1) * Math.abs(u || 0);
    o.list.push([d, f, k, w, u]);
  }
  return { from, to: all[all.length - 1], rows: Object.values(out) };
}
const DID = ["new buy", "bought more", "sold all", "sold some"];
const fundList = (m, o) => o.list.slice().reverse().slice(0, 14).map(([d, f, k, w, u]) => `<p class="small"><b>${esc(f)}</b> <span class="${k < 2 ? "up" : "down"}">${DID[k]}</span>${u ? ", " + big(u) : ""} on ${day(d)}<br><span class="quiet">${esc(m.funds[f][1] || m.funds[f][0])}</span></p>`).join("") + (o.list.length > 14 ? `<p class="small quiet">and ${o.list.length - 14} more</p>` : "");

/* ---------- pages ---------- */
/* color = the rules (K7 blue, K8 pink), dashes = Continuation */
const FOUR = [["k7", "fresh", "K7 Fresh"], ["k7", "cont", "K7 Continuation"], ["k8", "fresh", "K8 Fresh"], ["k8", "cont", "K8 Continuation"]];
const css = (v, a) => v + (a === "cont" ? " dash" : ""), called = () => FOUR.find(f => f[0] === UI.ver && f[1] === UI.acc)[2];
const both = () => Promise.all(["k7", "k7_continued", "k8", "k8_continued"].map(get)).then(([a, b, c, d]) => ({ k7: { fresh: a, cont: b }, k8: { fresh: c, cont: d } }));
const swap = () => `<div class="picks">${seg("ver", UI.ver, [["k7", "K7"], ["k8", "K8"]])}${seg("acc", UI.acc, [["fresh", "Fresh"], ["cont", "Continuation"]])}</div>`;
const last = (k, s) => k.lines[s] && k.lines[s].length ? k.lines[s][k.lines[s].length - 1][1] : 0;
const plus = v => (v > .05 ? "+" : "") + num(v);
const owns = k => k.start ? k.held : k.orders;

/* Where the money is: a circle by reason, and every stock as big as its share. The same five reasons and colors in both; a tap on one shows only its stocks. Works on the orders before the start and on what is owned after. */
const WHY = { jump: "Forecast jumps", double: "Doubled down", many: "On two or more lists", one: "On one list", safe: "Safe while tech is hot" };
const partsOf = o => Array.isArray(o.parts) ? o.parts : Object.keys(o.parts);
function whyOf(o) { const p = partsOf(o), n = p.filter(k => ["climb", "research", "recipe", "votes"].includes(k)).length; return p.includes("jump") ? "jump" : p.includes("double") ? "double" : n > 1 ? "many" : n ? "one" : "safe"; }
const pen = document.createElement("canvas").getContext("2d"), wideOf = (t, size) => { pen.font = `700 ${size < 12 ? "extra-condensed " : ""}${size}px Archivo, system-ui, sans-serif`; return pen.measureText(t).width; };
const money = (k, o) => usd(o.usd ?? o.share / 100 * k.money);
/* Rectangles as square as possible, biggest first. */
function squares(v, x, y, w, h) {
  const out = []; let i = 0, left = v.reduce((a, b) => a + b, 0);
  while (i < v.length) {
    const side = Math.min(w, h), k = w * h / left, row = []; let sum = 0, worst = Infinity;
    while (i + row.length < v.length) {
      const c = v[i + row.length] * k, t = (sum + c) / side, bad = Math.max(...[...row, c].map(a => Math.max(t * t / a, a / t / t)));
      if (bad > worst) break;
      row.push(c); sum += c; worst = bad;
    }
    const t = sum / side; let at = 0;
    for (const a of row) { out.push(w >= h ? [x, y + at, t, a / t] : [x + at, y, a / t, t]); at += a / t; }
    left -= sum / k; i += row.length;
    if (w >= h) { x += t; w -= t; } else { y += t; h -= t; }
  }
  return out;
}
function spread(A) {
  const k = A[UI.ver][UI.acc], all = owns(k).filter(o => o.share > 0).sort((a, b) => b.share - a.share), sum = all.reduce((a, o) => a + o.share, 0) || 1, by = {};
  all.forEach(o => { const g = by[whyOf(o)] ||= { v: 0, n: 0 }; g.v += o.share; g.n++; });
  const now = by[UI.why] ? UI.why : "", keys = Object.keys(WHY).filter(g => by[g]), one = all.find(o => o.t === UI.stock), mid = now ? by[now] : { v: sum, n: all.length };
  let turn = 0;
  const slice = g => { const a = turn, b = turn += by[g].v / sum, pad = keys.length > 1 ? .004 : 0, P = (t, q) => `${(100 + q * Math.sin(2 * Math.PI * t)).toFixed(2)} ${(100 - q * Math.cos(2 * Math.PI * t)).toFixed(2)}`, e = Math.max(a + .002, Math.min(b - pad, a + .9999)), big = e - a > .5 ? 1 : 0;
    return `<path class="w-${g} ${now && now !== g ? "off" : ""}" data-set="why" data-to="${now === g ? "" : g}" d="M${P(a, 96)}A96 96 0 ${big} 1 ${P(e, 96)}L${P(e, 58)}A58 58 0 ${big} 0 ${P(a, 58)}Z"/>`; };
  const W = Math.min(724, main.clientWidth - 36), H = W < 520 ? 440 : 400, box = squares(all.map(o => o.share), 0, 0, W, H);
  const card = o => { const g = whyOf(o), top = Math.max(...FOUR.map(([v, a]) => (owns(A[v][a]).find(q => q.t === o.t) || { share: 0 }).share));
    return `<div class="card" aria-live="polite"><p><b>${esc(short(o.n))}</b> <span class="quiet">${esc(o.t)}</span></p><p class="small quiet">Picked by: ${partsOf(o).map(p => PART[p] || p).join(", ")}.</p>
      ${FOUR.map(([v, a, name]) => { const q = owns(A[v][a]).find(q => q.t === o.t); return `<div class="four"><span>${name}</span><span><i class="${q ? "w-" + whyOf(q) : ""}" style="width:${q ? Math.max(1, q.share / top * 100) : 0}%"></i></span><b>${q ? money(A[v][a], q) : "none"}</b></div>`; }).join("")}</div>`; };
  return `<h2>Where the money ${k.start ? "is" : "goes"}</h2><p class="quiet">The circle shows why ${called()} ${k.start ? "owns" : "buys"} its stocks. Below it every stock is as big as its share. Tap a color or a stock.</p>${swap()}
    <div class="round"><svg viewBox="0 0 200 200" role="img" aria-label="${esc(keys.map(g => `${WHY[g]} ${num(by[g].v / sum * 100, 0)}%`).join(", "))}">${keys.map(slice).join("")}<text class="n" x="100" y="100">${num(mid.v / sum * 100, 0)}%</text><text x="100" y="119">${plural(mid.n, "stock")}</text></svg>
      <div class="whys">${keys.map(g => `<button type="button" data-set="why" data-to="${now === g ? "" : g}" aria-pressed="${now === g}"><i class="w-${g}"></i><span>${WHY[g]}</span><b>${num(by[g].v / sum * 100, 0)}%</b></button>`).join("")}</div></div>
    <div class="tiles" style="height:${H}px">${all.map((o, i) => { const [x, y, w, h] = box[i], g = whyOf(o), full = wideOf(o.t, 13) + 10 < w && h > 21, t = full || wideOf(o.t, 11) + 5 < w && h > 15; return `<button type="button" class="w-${g} ${now && now !== g && one !== o ? "off" : ""} ${full ? "" : "sm"}" data-set="stock" data-to="${one === o ? "" : esc(o.t)}" aria-pressed="${one === o}" aria-label="${esc(short(o.n))}, ${money(k, o)}" title="${esc(short(o.n))}, ${money(k, o)}" style="left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;width:${Math.max(1, w - 2).toFixed(1)}px;height:${Math.max(1, h - 2).toFixed(1)}px">${t ? `<b>${esc(o.t)}</b>` : ""}${full && h > 38 && w > 44 ? `<span>${money(k, o)}</span>` : ""}</button>`; }).join("")}</div>
    ${one ? card(one) : ""}`;
}

function doubles(A) {
  const at = {}; for (const v of ["k7", "k8"]) owns(A[v][UI.acc]).forEach(o => (at[o.t] ||= { t: o.t, n: o.n, k7: 0, k8: 0 })[v] = o.share);
  const has = o => Array.isArray(o.parts) ? o.parts.includes("double") : o.parts.double, r = owns(A.k8[UI.acc]).filter(has).map(o => at[o.t]).sort((a, b) => (b.k8 - b.k7) - (a.k8 - a.k7)), top = Math.max(...r.map(o => Math.max(o.k7, o.k8)), 1);
  return `<h2>Where K8 doubles down</h2><p class="quiet">Stocks that Climb and a second list agree on, only the stronger half. Everything else in K8 is the same as in K7, a little smaller.</p><div class="picks">${seg("acc", UI.acc, [["fresh", "Fresh"], ["cont", "Continuation"]])}</div>
    ${r.length ? `<p class="legend"><span><i class="key k7"></i>share of K7</span><span><i class="key k8"></i>share of K8</span></p>
    <ul class="rows">${r.map(o => `<li><div class="row"><span class="who"><b>${esc(o.t)}</b><span class="name">${esc(short(o.n))}</span></span><span class="cols"><span>${num(o.k7)}%</span><span>${num(o.k8)}%</span></span><span class="pair2" aria-hidden="true"><i class="k7" style="width:${o.k7 / top * 100}%"></i><i class="k8" style="width:${o.k8 / top * 100}%"></i></span></div></li>`).join("")}</ul>` : `<p>None right now: the lists don't agree on any stock.</p>`}`;
}
function promise(A) {
  const n = (A.k7.fresh.lines.k7 || []).length - 1, real = (k, i) => k.lines.k7[i][1] - k.lines.spy[i][1], K = FOUR.map(([v, a]) => [A[v][a], a === "cont" ? "continued" : "fresh"]);
  return `<h2>What the past says</h2><p class="quiet">Points ahead of SPY, the average of 52 start days. A single start can land far from it. After 3 months K8 was usually within 2 points of K7, so 3 months can show if it works as planned, not which one is better.</p>
    <table class="tight"><tr><th>After</th>${FOUR.map(f => `<th>${f[2].replace("Continuation", "Cont.")}</th>`).join("")}</tr>${A.k7.fresh.predicted.map((p, i) => `<tr><td>${p.label}</td>${K.map(([k, who]) => `<td>${plus(k.predicted[i][who])}${n >= p.days ? `<br><b class="${tone(real(k, p.days))}">${plus(real(k, p.days))} real</b>` : ""}</td>`).join("")}</tr>`).join("")}
    ${n > 0 ? `<tr><td>Real, ${plural(n, "day")}</td>${K.map(([k]) => `<td><b class="${tone(real(k, n))}">${plus(real(k, n))}</b></td>`).join("")}</tr>` : ""}</table>`;
}

async function account() {
  const [A, m] = await Promise.all([both(), get("moves").catch(() => null)]), k = A[UI.ver][UI.acc], F = A.k7.fresh, note = k.problem ? `<p class="notice">The accounts are not deciding anything right now: ${esc(k.problem)}.</p>` : "";
  main.className = "act-" + UI.ver;
  if (!F.start) {
    const top = Math.max(...k.orders.map(o => o.share), 1), show = UI.held ? k.orders : k.orders.slice(0, 15);
    main.innerHTML = `<h1>Four accounts start at the next market close</h1><p>${usd(F.money)} of pretend money each, for three months, against SPY and QQQ. <b>K8</b> is K7 plus doubling down where its lists agree. <b>Fresh</b> buys everything new, <b>Continuation</b> takes over what the tested version already owned.</p>${note}
      ${spread(A)}${doubles(A)}${promise(A)}
      <h2>What each will own</h2>${swap()}
      <ul class="rows">${show.map(o => `<li><div class="row"><span class="who"><b>${esc(o.t)}</b><span class="name">${esc(short(o.n))}</span></span><span class="num">${num(o.share)}%</span><span class="sub">${o.parts.map(p => PART[p]).join(", ")}</span><span></span><span class="share"><i style="width:${o.share / top * 100}%"></i></span></div></li>`).join("")}</ul>
      ${show.length < k.orders.length ? `<button class="all" data-set="held" data-to="1">Show all ${k.orders.length}</button>` : ""}`;
    return;
  }
  const s = last(F, "spy"), q = last(F, "qqq"), n = F.lines.k7.length, V = FOUR.map(([v, a, name]) => ({ v, a, name, k: A[v][a], r: last(A[v][a], "k7") })), best = V.slice().sort((a, b) => b.r - a.r)[0];
  const head = n < 2 ? "All four accounts bought their first stocks" : `${best.name} leads, ${gap(best.r - s, "SPY")}`;
  const x = scale(k.held), held = UI.held ? k.held : k.held.slice(0, 12), t = m ? tally(m, { days: 10 }) : null, by = {};
  if (t) t.rows.forEach(o => by[o.id] = o);
  const tech = k.heat && Math.max(k.heat.recipe, k.heat.votes) > k.hot, box = (key, name, v) => `<div><span><i class="key ${key}"></i>${name}</span><b>${pct(v)}</b></div>`;
  main.innerHTML = `<h1>${head}</h1><p class="quiet">Since ${day(F.start, 1)}, ${usd(F.money)} each. Prices to ${day(F.through)}.</p>${note}
    <div class="score six">${V.map(o => box(css(o.v, o.a), o.name, o.r)).join("")}${box("spy", "SPY", s)}${box("qqq", "QQQ", q)}</div>
    ${n > 2 ? `<div class="chart" id="c"></div>` : `<p class="quiet small">The chart starts after three days.</p>`}
    ${spread(A)}${doubles(A)}${promise(A)}
    <h2>What each owns</h2>${swap()}<p class="quiet">${plural(k.held.length, "stock")}, biggest first. Tap one for its story.${tech ? " Tech is hot, so part of the money waits in banks and industry." : ""}</p>${farNote(k.held)}
    <ul class="rows">${held.map(h => { const open = UI.open === h.t, g = by[h.id];
      return `<li><button type="button" class="row" data-set="open" data-to="${open ? "" : esc(h.t)}" aria-expanded="${open}"><span class="who"><b>${esc(h.t)}</b><span class="name">${esc(short(h.n))}</span></span><span class="num ${tone(h.ret)}">${pct(h.ret)}</span><span class="sub">${num(h.share)}% of the money</span><span class="sub r">${gap(h.ret - h.spy, "SPY")}</span>${track(h, x)}</button>
        ${open ? `<div class="more"><p>${usd(h.usd)} in it since ${day(h.since)}. ${gap(h.ret - h.qqq, "QQQ").replace(/^e/, "E")}. Last day ${pct(h.day)}.</p><p class="small quiet">Picked by ${Object.entries(h.parts).map(([p, v]) => `${PART[p]} (${num(v)}%)`).join(", ")}.</p>
          <h3>${called()}'s moves in ${esc(h.t)}</h3><ul class="rows">${k.moves.filter(v => v.t === h.t).slice(0, 8).map(v => moveRow(v, x, false)).join("")}</ul>
          <h3>What fund managers did, last 10 days</h3>${g ? fundList(m, g) : `<p class="quiet small">Nobody we track bought or sold it.</p>`}</div>` : ""}</li>`; }).join("")}</ul>
    ${held.length < k.held.length ? `<button class="all" data-set="held" data-to="1">Show all ${k.held.length}</button>` : ""}
    ${k.orders.length ? `<h3>${called()}'s orders for the next close</h3><p>${k.orders.map(o => `${o.parts.every(p => p.startsWith("sell")) ? "Sell" : "Buy"} <b>${esc(o.t)}</b>`).join(", ")}.</p>` : ""}
    <h2>Which part earns it</h2><p class="quiet">Points ahead of SPY. Each part gets a quarter of the money, forecast jumps come on top. The same in K7 and K8.</p>
    <table><tr><th>Part</th><th>Fresh</th><th>Continuation</th></tr>${Object.keys(F.parts).map(p => `<tr><td>${F.parts[p]}</td>${[F, A.k7.cont].map(a => `<td class="${tone(last(a, p) - s)}">${plus(last(a, p) - s)}</td>`).join("")}</tr>`).join("")}
      <tr><td>Doubling down<br><span class="quiet small">K8 less K7</span></td>${["fresh", "cont"].map(a => { const v = last(A.k8[a], "k7") - last(A.k7[a], "k7"); return `<td class="${tone(v)}">${plus(v)}</td>`; }).join("")}</tr></table>
    ${k.jumps.length ? `<h3>Forecast jumps, the same in all four</h3>${k.jumps.map(j => `<p class="small"><b>${esc(j.t)}</b> said sales will grow ${num(j.meant, 0)}%, up from ${num(j.before, 0)}%. Held until ${day(j.until, 1)}.</p>`).join("")}` : ""}
    <p class="quiet">Next check: Fresh ${day(A.k8.fresh.next)}, Continuation ${day(A.k8.cont.next)}. <a href="#/moves">See every move</a></p>`;
  if (n > 2) chart(document.getElementById("c"), [...V.map(o => [css(o.v, o.a), o.name, o.k.lines.k7]).reverse(), ["spy", "SPY", F.lines.spy], ["qqq", "QQQ", F.lines.qqq]].map(([key, name, pts]) => ({ key, name, pts })));
}

async function moves() {
  const k = (await both())[UI.ver][UI.acc];
  main.className = "act-" + UI.ver;
  if (!k.moves.length) { main.innerHTML = `<h1>No moves yet</h1><p>The first orders fill at the next market close. Every buy and sale will be listed here with its own return, next to SPY and QQQ over the same days.</p>`; return; }
  let r = k.moves.filter(m => (UI.which === "all" || (UI.which === "sold") === !!m.sold) && (!UI.part || m.part === UI.part));
  const lead = m => m.ret - m.spy, sorts = { new: (a, b) => (b.sold || b.bought).localeCompare(a.sold || a.bought), best: (a, b) => lead(b) - lead(a), worst: (a, b) => lead(a) - lead(b) };
  r = r.slice().sort(sorts[UI.sort]);
  const n = r.length, w = f => n ? Math.round(r.filter(f).length / n * 100) : 0, tot = r.reduce((a, m) => a + m.usd, 0) || 1, avg = f => r.reduce((a, m) => a + m.usd * f(m), 0) / tot, x = scale(k.moves);
  main.innerHTML = `<h1>${w(m => m.ret > m.spy)}% of these moves beat SPY</h1>${swap()}<p>${plural(n, "move")}. For the average dollar: ${pct(avg(m => m.ret))}, ${gap(avg(m => m.ret - m.spy), "SPY")} and ${gap(avg(m => m.ret - m.qqq), "QQQ")}.</p>
    <div class="picks">${seg("which", UI.which, [["all", "All"], ["open", "Still owned"], ["sold", "Sold"]])}
      <select data-pick="part" aria-label="Part"><option value="">Every part</option>${Object.entries(PART).map(([p, t]) => `<option value="${p}" ${p === UI.part ? "selected" : ""}>${t}</option>`).join("")}</select>
      <select data-pick="sort" aria-label="Order">${[["new", "Newest first"], ["best", "Best against SPY"], ["worst", "Worst against SPY"]].map(([p, t]) => `<option value="${p}" ${p === UI.sort ? "selected" : ""}>${t}</option>`).join("")}</select></div>
    ${farNote(k.moves)}<ul class="rows">${r.slice(0, UI.many).map(m => moveRow(m, x)).join("")}</ul>${n > UI.many ? `<button class="all" data-set="many" data-to="${UI.many + 80}">Show more</button>` : ""}
    <p class="quiet small">Returns are before the 0.15% paid on every trade. The totals on the first page have that taken off. What Continuation took over counts from the start day.</p>`;
}

/* Every stock K7 thinks about, strongest first. The two lines are exact: from "buy" up at least one list would buy it today, under "stop" no list keeps it (collector/ranking.py). */
async function ranks() {
  const [R, A] = await Promise.all([get("ranks"), both()]), k = A[UI.ver][UI.acc], mine = {}, LISTS = ["climb", "research", "recipe", "votes"];
  main.className = "act-" + UI.ver;
  (k.start ? k.held : []).forEach(h => mine[h.t] = h);
  const byList = h => h && [...LISTS, "double"].some(p => h.parts[p]), all = R.rows.map((o, i) => ({ ...o, i: i + 1 })), there = new Set(all.map(o => o.t));
  Object.values(mine).filter(h => byList(h) && !there.has(h.t)).forEach(h => all.push({ t: h.t, n: h.n, s: 0, p: [0, 0, 0, 0], on: 0, i: 0 }));
  const own = o => byList(mine[o.t]), edge = o => o.s < R.buy && (own(o) || o.s >= R.stop - 8 && o.s < R.stop + 10), q = UI.find.trim().toLowerCase();
  const risk = all.filter(o => own(o) && o.s < R.stop), fit = q ? o => o.t.toLowerCase().startsWith(q) || o.n.toLowerCase().includes(q) : { all: () => true, own, edge }[UI.show] || (() => true);
  const stopAt = all.filter(o => o.s >= R.stop).length, many = Math.max(UI.many, UI.show === "all" && !q ? stopAt + 25 : 0), r = all.filter(fit), show = r.slice(0, many), other = Object.values(mine).filter(h => !byList(h));
  const keep = LISTS.map(l => R.size[l][1]), why = o => o.p.map((v, i) => v && (v <= keep[i] * 1.5 || !o.p.some((w, j) => w && w / keep[j] < v / keep[i])) ? `${PART[LISTS[i]]} ${v}` : "").filter(Boolean).join(", ") || "No list ranks it anymore";
  const say = o => own(o) ? (o.s < R.stop ? `<span class="tag bad">owned, to be sold</span>` : `<span class="tag">owned</span>`) : o.far && o.s >= R.stop ? `<span class="tag no">ran too far to buy</span>` : o.odd && o.s >= R.stop ? `<span class="tag no">can't be bought</span>` : "";
  const line = (cls, name, text) => `<li class="cut ${cls}"><b>${name}</b><span>${text}</span></li>`;
  let out = "", was = null;
  show.forEach(o => {
    if (was !== null && was >= R.buy && o.s < R.buy) out += line("", `Buy line, ${R.buy} points`, "Above it, at least one list would buy the stock today. Below it, a stock is only kept if we already own it.");
    if (was !== null && was >= R.stop && o.s < R.stop) out += line("hard", `We stop owning here, ${R.stop} points`, "Below this line no list keeps the stock. If we own it, it is sold at its next check.");
    was = o.s;
    out += `<li><div class="row"><span class="who"><span class="place">${o.i || ""}</span><b>${esc(o.t)}</b><span class="name">${esc(short(o.n))}</span></span><span class="num">${num(o.s, 0)}</span><span class="sub">${why(o)}</span><span class="sub r">${say(o)}</span><span class="meter ${own(o) ? "mine" : ""}" aria-hidden="true"><i style="width:${o.s}%"></i><u style="left:${R.stop}%"></u><u style="left:${R.buy}%"></u></span></div></li>`;
  });
  const lead = all[0];
  main.innerHTML = `<h1>${esc(short(lead.n))} is the strongest stock right now</h1><p class="quiet">${plural(R.rows.length, "stock")} by total score, after the close on ${day(R.day)}. New every day.</p>${swap()}
    <p>${called()} ${risk.length ? `owns ${plural(risk.length, "stock")} below the line where we stop owning: ${risk.map(o => `<b>${esc(o.t)}</b>`).join(", ")}. ${risk.length === 1 ? "It goes" : "They go"} at the next check of the part that holds ${risk.length === 1 ? "it" : "them"}, unless ${risk.length === 1 ? "it climbs" : "they climb"} back.` : "owns nothing below the line where we stop owning."}</p>
    <div class="picks">${seg("show", UI.show, [["all", "All"], ["own", "Owned"], ["edge", "On the fringe"]])}<input type="search" data-find placeholder="Find a stock" aria-label="Find a stock" value="${esc(UI.find)}"></div>
    <p class="legend"><span><i class="key ${UI.ver}"></i>owned</span><span><i class="key none"></i>not owned</span><span>The numbers are its places on the lists.</span></p>
    ${show.length ? `<ol class="rows ranks">${out}</ol>` : `<p>No stock fits.</p>`}${r.length > show.length ? `<button class="all" data-set="many" data-to="${many + 100}">Show more</button>` : ""}
    <h2>How the score works</h2><p>A stock's score is its best place on our four lists. First place is worth 85, the last place we would still buy is worth ${R.buy}, and the last place we would still keep is worth ${R.stop}. Every other list that would buy it adds 5, so 100 is the most.</p><p>Climb and Research buy their top ${R.size.climb[0]} and keep a stock down to place ${R.size.climb[1]}. Recipe and Votes buy their top ${R.size.recipe[0]} and keep to place ${R.size.recipe[1]}.</p>
    ${other.length ? `<h2>Owned for other reasons</h2><p>These aren't bought for their place on a list, so the lines don't count for them. ${[["jump", "Forecast jumps"], ["waiting", "Where money waits while tech is hot"]].map(([p, t]) => { const z = other.filter(h => h.parts[p]); return z.length ? `${t}: ${z.map(h => `<b>${esc(h.t)}</b>`).join(", ")}.` : ""; }).join(" ")}</p>` : ""}`;
}

async function funds() {
  const [m, k] = await Promise.all([get("moves"), both().catch(() => null)]);
  main.className = "";
  const ids = v => new Set(k ? [...owns(k[v].fresh), ...owns(k[v].cont)].map(h => h.id) : []), fr = ids("k7"), co = ids("k8"), own = new Set([...fr, ...co]), t = tally(m), tag = id => !own.has(id) ? "" : `<span class="tag">${fr.has(id) && co.has(id) ? "K7 and K8 own it" : fr.has(id) ? "K7 owns it" : "K8 owns it"}</span>`, mineTag = o => tag(o.id);
  let r = t.rows;
  if (UI.mine) r = r.filter(o => own.has(o.id));
  const q = UI.find.trim().toLowerCase();
  if (q) r = r.filter(o => o.t.toLowerCase().startsWith(q) || o.n.toLowerCase().includes(q));
  const bal = o => o.buy.size - o.sell.size, buying = UI.side === "buy";
  r = (q ? r : r.filter(o => buying ? bal(o) > 0 : bal(o) < 0)).sort((a, b) => (buying ? 1 : -1) * (bal(b) - bal(a)) || (buying ? 1 : -1) * (b.net - a.net));
  const most = Math.max(1, ...r.map(o => Math.max(o.buy.size, o.sell.size)));
  const names = Object.entries(m.funds).filter(([f, v]) => (UI.who !== "picked" || v[2])).sort();
  const fundRows = () => { const f = UI.fund && m.funds[UI.fund] ? UI.fund : names[0][0], z = m.moves.filter(x => x[1] === f && x[0] >= t.from).reverse();
    return `<div class="picks"><select data-pick="fund" aria-label="Fund">${names.map(([a, v]) => `<option value="${a}" ${a === f ? "selected" : ""}>${a}: ${esc(v[1] || v[0])}</option>`).join("")}</select></div>
      ${z.length ? `<ul class="rows">${z.slice(0, 120).map(([d, , kd, s, w, u]) => `<li><div class="row"><span class="who"><b>${esc(m.stocks[s][0].split(" ")[0] || "?")}</b><span class="name">${esc(short(m.stocks[s][1]))}</span>${tag(s)}</span><span class="num ${kd < 2 ? "up" : "down"}">${u ? big(u) : ""}</span><span class="sub">${DID[kd]} on ${day(d)}</span><span class="sub r">${w != null ? num(w, w < 1 ? 2 : 1) + "% of the fund" : ""}</span></div></li>`).join("")}</ul>` : `<p>This fund made no real move in these days.</p>`}`; };
  const lead = r[0];
  main.innerHTML = `<h1>${UI.by === "stocks" && lead && !q ? `${buying ? "Most bought" : "Most sold"} by funds: ${esc(short(lead.n))}` : "What the funds are doing"}</h1>
    <p class="quiet">${day(t.from)} to ${day(t.to)}. Only real buys and sales count, not money flowing in and out of a fund.</p>
    <div class="picks">${seg("by", UI.by, [["stocks", "By stock"], ["funds", "By fund"]])}${pick("days", UI.days, "Time", [[1, "Last day"], [5, "Last 5 days"], [22, "Last month"]])}</div>
    ${UI.by === "funds" ? fundRows() : `<div class="picks">${seg("side", UI.side, [["buy", "Buying"], ["sell", "Selling"]])}${pick("group", UI.mine ? "mine" : UI.who, "Which", [["picked", "Managers' picks"], ["mine", "Our stocks"], ["all", "Index funds too"]])}</div><div class="picks"><input type="search" data-find placeholder="Find a stock" aria-label="Find a stock" value="${esc(UI.find)}"></div>
    ${r.length ? `<ul class="rows">${r.slice(0, UI.many).map(o => { const open = UI.open === o.id;
      return `<li><button type="button" class="row" data-set="open" data-to="${open ? "" : esc(o.id)}" aria-expanded="${open}"><span class="who"><b>${esc(o.t || "?")}</b><span class="name">${esc(short(o.n))}</span></span><span class="num ${tone(o.net)}">${o.net < 0 ? "\u2212" : "+"}${big(o.net)}</span><span class="sub">${plural(o.buy.size, "fund")} bought, ${o.sell.size} sold${mineTag(o)}</span><span></span><span class="duel" aria-hidden="true"><i class="s" style="width:${o.sell.size / most * 100}%"></i><i class="b" style="width:${o.buy.size / most * 100}%"></i></span></button>${open ? `<div class="more">${fundList(m, o)}</div>` : ""}</li>`; }).join("")}</ul>${r.length > UI.many ? `<button class="all" data-set="many" data-to="${UI.many + 80}">Show more</button>` : ""}` : `<p>Nothing here for these choices.</p>`}`}`;
}

async function rules() {
  main.className = "";
  const [k, p] = await Promise.all([get("k7"), get("past")]), f = k.fresh;
  main.innerHTML = `<h1>Fixed rules, and nobody steps in</h1><p>Four ways of picking stocks get a quarter of the money each. A computer runs them every day. There is no AI in it.</p>
    <ul class="rules">
      <li><b>Climb</b>30 of the 1,000 biggest US companies: the ones climbing most against SPY over the last half year and year. Being in the news helps a little, and the fifth that big managers own least is left out.</li>
      <li><b>Research</b>30 of the same 1,000: the ones that spend the most on research for what their stock costs. Same help from the news and the managers.</li>
      <li><b>Recipe</b>The 10 best of the 100 biggest tech companies by trend, news, what big managers own, and the last company report.</li>
      <li><b>Votes</b>The 10 big tech companies that most of our ten lists agree on.</li>
      <li><b>Forecast jumps</b>Up to six big tech companies that already make good money and just told investors sales will speed up a lot. 5% of the money each, held for six months. None is bought while the tech picks run hot; it waits until they cool down or the company reports again.</li></ul>
    <h2>K8 is K7 plus doubling down</h2><p>When Climb and also Research or Votes have the same stock near the top, K8 puts 5% more of the money on it. Only the half of those stocks that beat SPY most over the last half year, checked once a month. The money comes evenly from everything else, nothing is borrowed.</p>
    <h2>Four accounts, three months</h2><p>K7 and K8 each run twice, all from the same day with the same money. <b>Fresh</b> buys everything new. <b>Continuation</b> takes over what the tested version owned on Nov 11, 2026, carried on with live prices since. The rules stay as they are until Mar 30, 2027.</p>
    <h2>When it buys and sells</h2><p>Each part is split into small accounts that check the list once a month, on different days. A stock stays while it is still near the top. Orders fill at the next close and cost 0.15%.</p>
    <h2>The brakes</h2><p>When the tech picks have run more than 25 points past SPY in half a year, half of that money waits in banks and industry. A stock that already did 4.5 times as well as SPY over three years is not bought anymore by Climb, Recipe and Votes.</p>
    <h2>The same rules on the past</h2><p>One dollar from 2012 to November 2026. K7 made about 14 points a year more than SPY, K8 about 17. In their worst 12 months they were 9 and 10 behind.</p>
    <p class="legend"><span><i class="key k8"></i>K8</span><span><i class="key k7"></i>K7</span><span><i class="key spy"></i>SPY</span></p><div class="chart" id="c"></div>
    <p>Don't expect that again. The rules were found by looking at those same years. A smaller version on 2001 to 2012 beat SPY by only 4 a year and once fell 31 behind. About 5 a year is a fair hope, with bad years in between. In those older years doubling down added almost nothing: it needs giant winners like Nvidia.</p>
    <h2>How fresh the data is</h2><table>${[["Prices", f.prices, "every day"], ["Fund buys and sales", null, "every day"], ["Company reports", f.reports, "every day, usually a day after they come out"], ["News counts", f.news, "every week"], ["Big managers' reports", f.managers, "every quarter, about 45 days after it ends"], ["Company size, research and profit", f.sizes, "the official quarterly papers, a whole quarter at once, some weeks after it ends"]].map(([a, d, c]) => `<tr><td>${a}<br><span class="quiet small">${c}</span></td><td>${d ? "to " + day(d, 1) : ""}</td></tr>`).join("")}</table>
    <p><a href="https://github.com/kalebwolfgang/ai-fund-tracker/blob/main/K7_FORMULA.md">K7 as an equation</a></p>`;
  const past = i => p.map(r => [r[0], r[i]]);
  chart(document.getElementById("c"), [{ key: "k8", name: "K8", pts: past(3) }, { key: "k7", name: "K7", pts: past(1) }, { key: "spy", name: "SPY", pts: past(2) }], { log: true, fmt: v => "$" + v.toFixed(2) });
  const m = await get("moves").catch(() => null), cell = main.querySelectorAll("table tr")[1];
  if (m && cell) cell.lastElementChild.textContent = "to " + day(m.moves[m.moves.length - 1][0], 1);
}

/* ---------- moving around ---------- */
const PAGES = { "": account, ranks, moves, funds, rules };
const here = () => { const p = location.hash.replace(/^#\//, ""); return PAGES[p] ? p : ""; };
async function draw() {
  try { await PAGES[here()](); }
  catch (e) { console.error(e); main.innerHTML = `<h1>The data didn't load</h1><p>Check your connection, then reload the page.</p>`; }
}
function go() {
  Object.assign(UI, { open: null, many: 40, held: false, gaps: false, find: "" });
  document.querySelectorAll("nav a").forEach(a => a.dataset.nav === here() ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  draw().then(() => scrollTo(0, 0));
}
main.addEventListener("click", e => {
  const b = e.target.closest("[data-set]");
  if (!b) return;
  const { set, to } = b.dataset;
  UI[set] = ["days", "many"].includes(set) ? +to : ["held", "mine", "gaps"].includes(set) ? !!to : to || null;
  if (!["open", "many", "held", "gaps", "why", "stock"].includes(set)) Object.assign(UI, { open: null, many: 40 });
  const y = scrollY, sel = `[data-set="${set}"][data-to="${set === "open" ? (to ? "" : CSS.escape(b.dataset.was || "")) : CSS.escape(to)}"]`;
  draw().then(() => { scrollTo(0, y); main.querySelector(sel)?.focus({ preventScroll: true }); });
});
main.addEventListener("change", e => { const n = e.target.dataset.pick, v = e.target.value;
  if (!n) return;
  if (n === "group") Object.assign(UI, { mine: v === "mine", who: v === "all" ? "all" : "picked" });
  else UI[n] = n === "days" ? +v : v;
  Object.assign(UI, { many: 40, open: null });
  draw().then(() => main.querySelector(`[data-pick="${n}"]`)?.focus({ preventScroll: true })); });
let wait;
main.addEventListener("input", e => {
  if (!("find" in e.target.dataset)) return;
  UI.find = e.target.value; clearTimeout(wait);
  wait = setTimeout(() => draw().then(() => { const i = main.querySelector("[data-find]"); i.focus(); i.setSelectionRange(i.value.length, i.value.length); }), 250);
});
let wide = innerWidth;
addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; draw(); } });
addEventListener("hashchange", go);
go();
