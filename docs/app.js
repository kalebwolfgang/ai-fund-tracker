/* AI Fund Tracker website. Plain JavaScript, no libraries.
   Reads the files in data/ that collector/site_data.py writes after each daily run. */
(function () {
  'use strict';
  const main = document.getElementById('main');
  const cache = {};
  const get = (name) => cache[name] || (cache[name] = fetch('data/' + name, {cache: 'no-cache'}).then((r) => {
    if (!r.ok) throw new Error(name + ' could not be loaded (' + r.status + ')');
    return r.json();
  }));

  /* ---------- formatting ---------- */
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const day = (d) => { if (!d) return ''; const [y, m, dd] = d.split('-'); return MONTHS[+m - 1] + ' ' + (+dd) + ', ' + y; };
  const shortDay = (d) => { if (!d) return ''; const [, m, dd] = d.split('-'); return MONTHS[+m - 1] + ' ' + (+dd); };
  const money = (v) => {
    if (v == null) return '';
    const a = Math.abs(v), s = v < 0 ? '-' : '';
    if (a >= 1e9) return s + '$' + (a / 1e9).toFixed(a >= 1e10 ? 1 : 2) + 'B';
    if (a >= 1e6) return s + '$' + (a / 1e6).toFixed(a >= 1e8 ? 0 : 1) + 'M';
    if (a >= 1e3) return s + '$' + (a / 1e3).toFixed(0) + 'K';
    return s + '$' + a.toFixed(0);
  };
  // State Street files carry no dollar values; those are worked out as weight x fund size and marked.
  const val = (v, est) => v == null ? '' : est ? '<span class="est" title="Estimated from the holding\'s weight and the fund\'s size that day">' + money(v) + '</span>' : money(v);
  const int = (v) => v == null ? '' : Math.round(v).toLocaleString('en-US');
  const pct = (v, d = 2) => v == null ? '' : v.toFixed(d) + '%';
  const signed = (v, d = 1) => v == null ? '' : (v > 0 ? '+' : '') + v.toFixed(d) + '%';
  const price = (v) => v == null ? '' : '$' + (v >= 100 ? v.toFixed(2) : v.toPrecision(4));
  const stockHref = (id) => '#/stock/' + encodeURIComponent(id);
  const fundHref = (f) => '#/fund/' + encodeURIComponent(f);
  // US listings carry an exchange code in some files (NVDA UQ, ANT US); drop it so the same stock reads the same everywhere.
  const tk = (t) => (t || '').replace(/ (US|UQ|UN|UW|UA|UR|UP|UF|UV)$/, '');
  const tkOrName = (it) => it.ticker ? tk(it.ticker) : (it.name || '').slice(0, 24);
  const bucket = (b) => '<span class="bk b-' + esc(b) + '">' + esc(b) + '</span>';
  const plural = (n, one, many) => n + ' ' + (n === 1 ? one : (many || one + 's'));

  /* ---------- company strip: 21 squares grouped by bucket ---------- */
  function strip(summary, moved, held, side) {
    const movedSet = new Set(moved || []), heldSet = new Set(held || []);
    const groups = summary.buckets.map((b) => {
      const cs = summary.companies.filter((c) => summary.company_bucket[c] === b);
      return '<span class="grp b-' + b + '">' + cs.map((c) => {
        const cls = movedSet.has(c) ? 'moved' : heldSet.has(c) ? 'held' : '';
        const what = movedSet.has(c) ? (side === 'out' ? 'sold' : 'bought') : heldSet.has(c) ? 'holds' : 'does not hold';
        return '<i class="' + cls + '" title="' + esc(c + ' ' + what) + '"></i>';
      }).join('') + '</span>';
    }).join('');
    const label = (moved || []).length + ' of ' + summary.companies.length + ' companies ' + (side === 'out' ? 'sold' : 'bought');
    return '<span class="strip ' + (side || '') + '" role="img" aria-label="' + esc(label) + '">' + groups + '</span>';
  }
  const legend = (summary) => '<div class="legend">' + summary.buckets.map(bucket).join('') +
    '<span>Filled square: bought (or sold) lately. Outline: holds it.</span></div>';

  /* ---------- sortable table ---------- */
  function table(cols, rows, opts = {}) {
    const id = 't' + Math.random().toString(36).slice(2, 8);
    let sortKey = opts.sort || null, dir = opts.dir || -1, shown = opts.page || 0;
    const wrap = document.createElement('div');
    function draw() {
      let data = rows.slice();
      if (sortKey) {
        const col = cols.find((c) => c.key === sortKey);
        const val = col.sortValue || ((r) => r[sortKey]);
        data.sort((a, b) => {
          const x = val(a), y = val(b);
          if (x == null && y == null) return 0;
          if (x == null) return 1;
          if (y == null) return -1;
          return (typeof x === 'string' ? x.localeCompare(y) : x - y) * dir;
        });
      }
      const total = data.length;
      if (shown) data = data.slice(0, shown);
      wrap.innerHTML = '<div class="table-scroll"><table id="' + id + '"><thead><tr>' + cols.map((c) =>
        '<th class="' + (c.num ? 'n ' : '') + (c.noSort ? '' : 'sort ') + (c.cls || '') + '" data-key="' + c.key + '"' +
        (c.key === sortKey ? ' aria-sort="' + (dir > 0 ? 'ascending' : 'descending') + '"' : '') +
        (c.noSort ? '' : ' tabindex="0"') + '>' + esc(c.label) + '</th>').join('') +
        '</tr></thead><tbody>' + data.map((r) => '<tr' + (opts.rowClass ? ' class="' + opts.rowClass(r) + '"' : '') + '>' +
          cols.map((c) => '<td class="' + (c.num ? 'n ' : '') + (c.cls || '') + '">' + (c.render ? c.render(r) : esc(r[c.key])) + '</td>').join('') +
        '</tr>').join('') + '</tbody></table></div>' +
        (shown && total > shown ? '<button class="more">Show ' + Math.min(opts.page, total - shown) + ' more of ' + total.toLocaleString('en-US') + '</button>' : '');
      wrap.querySelectorAll('th.sort').forEach((th) => {
        const go = () => {
          const k = th.dataset.key;
          if (k === sortKey) dir = -dir; else { sortKey = k; dir = cols.find((c) => c.key === k).num ? -1 : 1; }
          draw();
        };
        th.onclick = go;
        th.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
      });
      const more = wrap.querySelector('button.more');
      if (more) more.onclick = () => { shown += opts.page; draw(); };
    }
    draw();
    return wrap;
  }

  // Search words and filters live in the link (#/stocks?q=nvda), so a link can be shared or bookmarked.
  const params = () => new URLSearchParams((location.hash.split('?')[1]) || '');
  function setParams(obj) {
    const base = location.hash.split('?')[0] || '#/';
    const p = new URLSearchParams();
    Object.entries(obj).forEach(([k, v]) => { if (v !== '' && v != null && v !== false) p.set(k, v === true ? '1' : v); });
    const q = p.toString();
    history.replaceState(null, '', base + (q ? '?' + q : ''));
  }
  const sizeNote = {'shares x NAV': 'Worked out as shares out times price per share', 'holdings total': 'Added up from the fund\'s holdings'};
  const size = (v, src) => v == null ? '' : sizeNote[src] ? '<span class="est" title="' + sizeNote[src] + '">' + money(v) + '</span>' : money(v);

  /* ---------- line chart (plain SVG) ----------
     One y-axis only. Series: {name, color, dash, points: [[date, value], ...]}.
     Dates are placed one step apart (trading days), a crosshair snaps to the
     nearest day and a tooltip lists every series' value. */
  const FUND_COLORS = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac'];
  const BENCH = {SPY: {color: '#3d4655', dash: '6 4', label: 'SPY (S&P 500)'}, QQQ: {color: '#8a94a3', dash: '2 3', label: 'QQQ (Nasdaq-100)'}};
  function lineChart(box, series, opts = {}) {
    const fmt = opts.fmt || ((v) => v.toFixed(2));
    const dates = [...new Set(series.flatMap((s) => s.points.map((p) => p[0])))].sort();
    if (dates.length < 2) { box.innerHTML = '<p class="empty">' + (opts.empty || 'Not enough days yet to draw a line.') + '</p>'; return; }
    const idx = Object.fromEntries(dates.map((d, i) => [d, i]));
    const draw = () => {
      const W = Math.max(300, box.clientWidth || 640), H = opts.height || 260;
      const m = {l: 56, r: series.length <= 4 && W > 560 ? 120 : 14, t: 12, b: 28};
      const vals = series.flatMap((s) => s.points.map((p) => p[1])).filter((v) => v != null);
      let lo = Math.min(...vals), hi = Math.max(...vals);
      if (opts.zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
      if (lo === hi) { lo -= 1; hi += 1; }
      const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
      const step = niceStep((hi - lo) / 5);
      const ticks = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) ticks.push(+v.toFixed(10));
      const x = (i) => m.l + (W - m.l - m.r) * (dates.length === 1 ? 0.5 : i / (dates.length - 1));
      const y = (v) => m.t + (H - m.t - m.b) * (1 - (v - lo) / (hi - lo));
      const xt = []; const every = Math.max(1, Math.ceil(dates.length / Math.max(2, Math.floor((W - m.l - m.r) / 90))));
      for (let i = 0; i < dates.length; i += every) xt.push(i);
      let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="' + esc(opts.label || 'Line chart') + '">';
      svg += ticks.map((v) => '<line class="grid' + (opts.zero && v === 0 ? ' zero' : '') + '" x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + y(v) + '" y2="' + y(v) + '"/>' +
        '<text class="tick" x="' + (m.l - 8) + '" y="' + (y(v) + 4) + '" text-anchor="end">' + esc(fmt(v)) + '</text>').join('');
      svg += xt.map((i) => '<text class="tick" x="' + x(i) + '" y="' + (H - 8) + '" text-anchor="' + (i === 0 ? 'start' : i === dates.length - 1 ? 'end' : 'middle') + '">' + esc(shortDay(dates[i])) + '</text>').join('');
      const ends = [];
      series.forEach((s) => {
        const pts = s.points.filter((p) => p[1] != null && p[0] in idx);
        if (!pts.length) return;
        const d = pts.map((p, j) => (j ? 'L' : 'M') + x(idx[p[0]]).toFixed(1) + ' ' + y(p[1]).toFixed(1)).join('');
        svg += '<path d="' + d + '" fill="none" stroke="' + s.color + '" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"' + (s.dash ? ' stroke-dasharray="' + s.dash + '"' : '') + '/>';
        if (pts.length === 1) svg += '<circle cx="' + x(idx[pts[0][0]]) + '" cy="' + y(pts[0][1]) + '" r="4" fill="' + s.color + '"/>';
        const last = pts[pts.length - 1];
        ends.push({s, y: y(last[1]), v: last[1]});
      });
      if (m.r > 20) {   // names at the line ends, nudged apart so they don't overlap
        ends.sort((a, b) => a.y - b.y);
        for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
        svg += ends.map((e) => '<text class="endlabel" x="' + (W - m.r + 8) + '" y="' + (e.y + 4) + '">' + esc(e.s.short || e.s.name) + ' ' + esc(fmt(e.v)) + '</text>').join('');
      }
      svg += '<line class="cross" x1="0" x2="0" y1="' + m.t + '" y2="' + (H - m.b) + '" visibility="hidden"/>';
      svg += '<rect class="hit" x="' + m.l + '" y="' + m.t + '" width="' + (W - m.l - m.r) + '" height="' + (H - m.t - m.b) + '" fill="transparent"/></svg>';
      const legend = series.length > 1 ? '<div class="chart-legend">' + series.map((s) => '<span><svg width="22" height="8"><line x1="1" x2="21" y1="4" y2="4" stroke="' + s.color +
        '" stroke-width="2"' + (s.dash ? ' stroke-dasharray="' + s.dash + '"' : '') + '/></svg>' + esc(s.name) + '</span>').join('') + '</div>' : '';
      box.innerHTML = '<div class="chart-wrap">' + svg + '<div class="tip" hidden></div></div>' + legend;
      const svgEl = box.querySelector('svg.chart'), cross = svgEl.querySelector('.cross'), tip = box.querySelector('.tip');
      const show = (evt) => {
        const r = svgEl.getBoundingClientRect();
        const px = evt.clientX - r.left;
        const i = Math.max(0, Math.min(dates.length - 1, Math.round((px - m.l) / ((W - m.l - m.r) / Math.max(1, dates.length - 1)))));
        cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('visibility', 'visible');
        const rows = series.map((s) => { const p = s.points.find((q) => q[0] === dates[i]); return p && p[1] != null ?
          '<div><i style="background:' + s.color + '"></i>' + esc(s.name) + ' <b>' + esc(fmt(p[1])) + '</b></div>' : ''; }).join('');
        tip.innerHTML = '<div class="tip-date">' + esc(day(dates[i])) + '</div>' + (rows || '<div>No data this day</div>');
        tip.hidden = false;
        const tx = x(i) + 12, tw = tip.offsetWidth;
        tip.style.left = (tx + tw > W ? x(i) - tw - 12 : tx) + 'px';
        tip.style.top = m.t + 'px';
      };
      svgEl.querySelector('.hit').addEventListener('pointermove', show);
      svgEl.querySelector('.hit').addEventListener('pointerdown', show);
      svgEl.querySelector('.hit').addEventListener('pointerleave', () => { cross.setAttribute('visibility', 'hidden'); tip.hidden = true; });
    };
    draw();
    let t; const onResize = () => { clearTimeout(t); t = setTimeout(() => { if (document.body.contains(box)) draw(); else window.removeEventListener('resize', onResize); }, 150); };
    window.addEventListener('resize', onResize);
  }
  function niceStep(raw) {
    const p = Math.pow(10, Math.floor(Math.log10(raw))), n = raw / p;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p;
  }
  /* Performance: each line is the % change from the first day of the period. */
  const PERIODS = [['1m', '1 month', 31], ['3m', '3 months', 92], ['6m', '6 months', 183], ['ytd', 'This year', null], ['1y', '1 year', 366], ['all', 'All', 99999]];
  function periodStart(key, lastDate) {
    const end = new Date(lastDate + 'T12:00:00');
    if (key === 'ytd') return end.getFullYear() + '-01-01';
    const days = (PERIODS.find((p) => p[0] === key) || PERIODS[5])[2];
    return new Date(end - days * 864e5).toISOString().slice(0, 10);
  }
  function rebase(points, start, end) {
    const pts = points.filter((p) => p[0] >= start && (!end || p[0] <= end));
    if (!pts.length) return [];
    const base = pts[0][1];
    return pts.map((p) => [p[0], (p[1] / base - 1) * 100]);
  }
  function perfChart(box, perf, funds, period, note) {
    const own = funds.map((f) => perf.funds[f] || []);
    const firstFund = own.filter((p) => p.length).map((p) => p[0][0]).sort().pop();
    // The chart ends on the chosen funds' latest day, so a benchmark line never runs on past them.
    const last = own.flat().map((p) => p[0]).sort().pop();
    if (!firstFund || !last) { box.innerHTML = '<p class="empty">No prices saved for this fund yet.</p>'; return; }
    // The period starts where every chosen fund has a price, so the lines start together at 0%.
    const start = [periodStart(period, last), firstFund].sort().pop();
    const series = funds.map((f, i) => ({name: f, short: f, color: FUND_COLORS[i % FUND_COLORS.length], points: rebase(perf.funds[f] || [], start, last)}));
    Object.entries(BENCH).forEach(([t, b]) => { if (perf.benchmarks[t]) series.push({name: b.label, short: t, color: b.color, dash: b.dash, points: rebase(perf.benchmarks[t], start, last)}); });
    lineChart(box, series, {fmt: (v) => signed(v, 1), zero: true, label: 'Price change since ' + day(start),
      empty: 'Prices start building up from the first collection day. Check back after a few more days.'});
    if (note) note.textContent = 'Change in price since ' + day(start) + '. Price only: dividends are not added back. ' +
      (perf.benchmarks.QQQ && perf.benchmarks.QQQ[0][0] > start ? 'The QQQ line starts ' + day(perf.benchmarks.QQQ[0][0]) + ', when its daily price began to be saved.' : '');
  }
  function periodButtons(current, onPick) {
    const wrap = document.createElement('div');
    wrap.className = 'periods'; wrap.setAttribute('role', 'group'); wrap.setAttribute('aria-label', 'Period');
    PERIODS.forEach(([k, label]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === current);
      b.onclick = () => { wrap.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); onPick(k); };
      wrap.appendChild(b);
    });
    return wrap;
  }

  function page(html) { main.innerHTML = html; main.focus({preventScroll: true}); window.scrollTo(0, 0); }
  function mount(sel, el) { const box = main.querySelector(sel); box.innerHTML = ''; box.appendChild(el); }

  /* ---------- Overlap (home) ---------- */
  async function overlap() {
    const [summary, alerts] = await Promise.all([get('summary.json'), get('alerts.json')]);
    const r = summary.rules;
    const win = summary.window_dates;
    page('<h1>Where fund companies are moving together</h1>' +
      '<p class="lede">Stocks that ' + r.watch_at + ' or more of the ' + summary.companies.length + ' fund companies added or bought more of ' +
      (win.length > 1 ? 'between ' + shortDay(win[0]) + ' and ' + day(win[win.length - 1]) : 'in the last ' + r.window + ' collection days') +
      '. ' + r.alert_at + ' or more companies, with at least one Scout or Picker among them, is an alert. Scouts tend to move first; Confirmers show a theme has gone mainstream. <a href="#/about">How this works</a></p>' +
      (summary.behind.length ? '<p class="notice">' + plural(summary.behind.length, 'fund') + ' had no new holdings for more than 2 collection days, so ' +
        (summary.behind.length === 1 ? 'its' : 'their') + ' moves may be missing: ' + summary.behind.map((f) => '<a href="' + fundHref(f) + '">' + esc(f) + '</a>').join(', ') +
        '. <a href="#/funds?behind=1">See which</a>.</p>' : '') +
      legend(summary) + '<h2>Buying</h2><div id="in"></div><h2>Selling</h2><div id="out"></div>');
    const cols = (side) => [
      {key: 'name', label: 'Stock', render: (a) => '<a href="' + stockHref(a.id) + '"><span class="tk">' + esc(tk(a.ticker)) + '</span></a> ' +
        '<span class="sub">' + esc(a.name) + '</span>'},
      {key: 'count', label: 'Companies', num: true, render: (a) => '<span class="count">' + a.count + '<small> of ' + summary.companies.length + '</small></span>'},
      {key: 'strip', label: 'Which companies', noSort: true, render: (a) => strip(summary, a.companies, a.held_by, side)},
      {key: 'level', label: '', noSort: true, cls: 'hide-sm', render: (a) => '<span class="lvl ' + a.level + '">' +
        (a.level === 'alert' ? 'Alert' : a.index_only ? 'Index funds only' : 'Watch') + '</span>'},
      {key: 'lead', label: 'Who is moving', num: true, cls: 'hide-sm', sortValue: (a) => a.lead,
        render: (a) => summary.buckets.filter((b) => a.buckets[b]).map((b) => plural(a.buckets[b], b)).join(', ')},
    ];
    for (const side of ['in', 'out']) {
      const rows = alerts.filter((a) => a.side === side);
      if (!rows.length) {
        main.querySelector('#' + side).innerHTML = '<p class="empty">' + (summary.funds_with_two_days < summary.funds / 2
          ? '<strong>Nothing to compare yet.</strong> A change needs two days of holdings for a fund; ' + summary.funds_with_two_days + ' of ' + summary.funds +
            ' funds have that so far. This fills in after the next collection.'
          : 'No stock has ' + r.watch_at + ' or more companies ' + (side === 'in' ? 'buying' : 'selling') + ' it right now.') + '</p>';
        continue;
      }
      mount('#' + side, table(cols(side), rows, {sort: 'count', rowClass: (a) => (a.level === 'alert' ? 'alert' : '') + (side === 'out' ? ' sell' : '')}));
    }
  }

  /* ---------- Changes ---------- */
  async function changes() {
    const [summary, all] = await Promise.all([get('summary.json'), get('changes.json')]);
    const dates = [...new Set(all.map((c) => c.date))].sort().reverse();
    const companies = summary.companies;
    page('<h1>What each fund changed</h1><p class="lede">Each fund compared with its own previous file. "Bought more" and "Sold some" mean the share count moved ' +
      summary.rules.move_pct + '% or more beyond the fund\'s own growth or shrinking that day.</p>' +
      '<div class="controls"><select id="d" aria-label="Date">' + dates.map((d) => '<option value="' + d + '">' + day(d) + '</option>').join('') + '</select>' +
      '<select id="c" aria-label="Company"><option value="">All companies</option>' + companies.map((c) => '<option>' + esc(c) + '</option>').join('') + '</select>' +
      '<label class="check"><input type="checkbox" id="only" checked> Only funds with changes</label></div><div id="list"></div>');
    const pr = params();
    if (pr.get('d') && dates.includes(pr.get('d'))) main.querySelector('#d').value = pr.get('d');
    if (pr.get('c')) main.querySelector('#c').value = pr.get('c');
    if (pr.get('all')) main.querySelector('#only').checked = false;
    if (!dates.length) {
      main.querySelector('#list').innerHTML = '<p class="empty"><strong>No changes yet.</strong> Each fund needs two days of holdings before there is anything to compare. This fills in after the next collection.</p>';
      return;
    }
    const fundsInfo = await get('funds.json');
    const info = Object.fromEntries(fundsInfo.map((f) => [f.fund, f]));
    const list = (items, kind) => '<span class="moves">' + items.map((it) => '<a href="' + stockHref(it.id) + '" title="' + esc(it.name) + '">' +
      esc(tkOrName(it)) + '</a>' + (it.change_pct != null ? '<span class="pct">' + signed(it.change_pct, 0) + '</span>' : '')).join('') + '</span>';
    const draw = () => {
      const d = main.querySelector('#d').value, c = main.querySelector('#c').value, only = main.querySelector('#only').checked;
      setParams({d: d === dates[0] ? '' : d, c, all: !only});
      const rows = all.filter((x) => x.date === d && (!c || info[x.fund].company === c) &&
        (!only || x.added.length + x.sold.length + x.raised.length + x.cut.length));
      if (!rows.length) { main.querySelector('#list').innerHTML = '<p class="empty">No fund changed anything on that day with these filters.</p>'; return; }
      mount('#list', table([
        {key: 'fund', label: 'Fund', render: (x) => '<a class="tk" href="' + fundHref(x.fund) + '">' + esc(x.fund) + '</a><span class="sub">' + esc(info[x.fund].name || info[x.fund].company) + '</span>'},
        {key: 'added', label: 'Added', sortValue: (x) => x.added.length, render: (x) => list(x.added)},
        {key: 'raised', label: 'Bought more', sortValue: (x) => x.raised.length, render: (x) => list(x.raised)},
        {key: 'cut', label: 'Sold some', sortValue: (x) => x.cut.length, render: (x) => list(x.cut)},
        {key: 'sold', label: 'Sold out', sortValue: (x) => x.sold.length, render: (x) => list(x.sold)},
        {key: 'fund_move_pct', label: 'Fund grew', num: true, cls: 'hide-sm', render: (x) => '<span class="' + (x.fund_move_pct > 0 ? 'up' : x.fund_move_pct < 0 ? 'down' : '') + '">' + signed(x.fund_move_pct) + '</span>'},
      ], rows, {sort: 'fund', dir: 1}));
    };
    main.querySelectorAll('#d, #c, #only').forEach((el) => { el.onchange = draw; });
    draw();
  }

  /* ---------- Stocks ---------- */
  async function stocks() {
    const [summary, all] = await Promise.all([get('summary.json'), get('stocks.json')]);
    page('<h1>Every stock the funds hold</h1><p class="lede">' + all.length.toLocaleString('en-US') + ' stocks across ' + summary.funds +
      ' funds, from each fund\'s latest file. Search by name or ticker, or sort by how many companies hold a stock.</p>' +
      '<div class="controls"><input type="search" id="q" placeholder="Search stocks, e.g. NVDA or Anthropic" aria-label="Search stocks"></div><div id="list"></div>');
    const cols = [
      {key: 'name', label: 'Stock', render: (s) => '<a href="' + stockHref(s.id) + '"><span class="tk">' + esc(tk(s.ticker)) + '</span></a><span class="sub">' + esc(s.name) + '</span>'},
      {key: 'companies', label: 'Companies', num: true},
      {key: 'funds', label: 'Funds', num: true},
      {key: 'value', label: 'Held by these funds', num: true, render: (s) => val(s.value, s.value_est)},
      {key: 'price', label: 'Price', num: true, cls: 'hide-sm', render: (s) => price(s.price)},
      {key: 'moved', label: 'Lately', noSort: true, render: (s) => [
        s.moved_in.length ? '<span class="up">' + plural(s.moved_in.length, 'company', 'companies') + ' bought</span>' : '',
        s.moved_out.length ? '<span class="down">' + plural(s.moved_out.length, 'company', 'companies') + ' sold</span>' : ''].filter(Boolean).join(', ')},
    ];
    const q = main.querySelector('#q');
    q.value = params().get('q') || '';
    const draw = () => {
      const t = q.value.trim().toLowerCase();
      setParams({q: q.value.trim()});
      const rows = t ? all.filter((s) => (s.ticker || '').toLowerCase().startsWith(t) || s.name.toLowerCase().includes(t) ||
        s.listings.some((l) => l.toLowerCase().startsWith(t))) : all;
      if (!rows.length) { main.querySelector('#list').innerHTML = '<p class="empty">No stock matches "' + esc(q.value) + '". Try the company name or a shorter ticker.</p>'; return; }
      mount('#list', table(cols, rows, {sort: 'companies', page: 100}));
    };
    let timer;
    q.oninput = () => { clearTimeout(timer); timer = setTimeout(draw, 120); };
    draw();
  }

  /* ---------- one stock ---------- */
  async function stock(id) {
    const [summary, all, changesAll, alerts] = await Promise.all([get('summary.json'), get('stocks.json'), get('changes.json'), get('alerts.json')]);
    const s = all.find((x) => x.id === id);
    const moves = [];
    changesAll.forEach((c) => ['added', 'raised', 'cut', 'sold'].forEach((k) => c[k].forEach((it) => {
      if (it.id === id) moves.push({date: c.date, fund: c.fund, kind: k, change_pct: it.change_pct, name: it.name, ticker: it.ticker});
    })));
    if (!s && !moves.length) {
      page('<p class="crumb"><a href="#/stocks">Stocks</a></p><h1>Stock not found</h1><p class="empty">No fund holds this stock in its latest file. Search the <a href="#/stocks">stock list</a> instead.</p>');
      return;
    }
    const name = s ? s.name : moves[0].name, ticker = s ? s.ticker : moves[0].ticker;
    const alert = alerts.find((a) => a.id === id && a.side === 'in');
    const fundsInfo = Object.fromEntries((await get('funds.json')).map((f) => [f.fund, f]));
    const heldBy = s ? [...new Set(s.holders.map((h) => h.company))] : [];
    page('<p class="crumb"><a href="#/stocks">Stocks</a></p><div class="title-row"><h1>' + esc(name) + '</h1>' +
      (ticker ? '<span class="tk">' + esc(tk(ticker)) + '</span>' : '') + '</div>' +
      '<ul class="facts">' +
      (s ? '<li><span class="v">' + s.companies + ' of ' + summary.companies.length + '</span><span class="k">companies hold it</span></li>' +
        '<li><span class="v">' + s.funds + '</span><span class="k">funds hold it</span></li>' +
        '<li><span class="v">' + val(s.value, s.value_est) + '</span><span class="k">held by these funds' + (s.value_est ? ' (partly estimated)' : '') + '</span></li>' +
        (s.price ? '<li><span class="v">' + price(s.price) + '</span><span class="k">price in the latest files</span></li>' : '') : '<li><span class="v">0</span><span class="k">funds hold it now</span></li>') +
      '</ul>' +
      (s && s.listings.length ? '<p class="note">Also held as ' + s.listings.map(esc).join(', ') + ' (other listings of the same company, counted together here).</p>' : '') +
      '<p>' + strip(summary, alert ? alert.companies : (s ? s.moved_in : []), heldBy, 'in') + '</p>' + legend(summary) +
      '<h2>Recent moves</h2><div id="moves"></div><h2>Who holds it</h2><div id="holders"></div>');
    if (moves.length) {
      const word = {added: 'Added', raised: 'Bought more', cut: 'Sold some', sold: 'Sold out'};
      mount('#moves', table([
        {key: 'date', label: 'Date', render: (m) => day(m.date)},
        {key: 'fund', label: 'Fund', render: (m) => '<a class="tk" href="' + fundHref(m.fund) + '">' + esc(m.fund) + '</a><span class="sub">' + esc(fundsInfo[m.fund].company) + '</span>'},
        {key: 'kind', label: 'What changed', render: (m) => '<span class="' + (m.kind === 'added' || m.kind === 'raised' ? 'up' : 'down') + '">' + word[m.kind] +
          (m.change_pct != null ? ' (' + signed(m.change_pct, 0) + ' shares)' : '') + '</span>'},
      ], moves, {sort: 'date'}));
    } else {
      main.querySelector('#moves').innerHTML = '<p class="empty">No fund added, sold or changed this stock by much in the last ' + summary.rules.window + ' collection days.</p>';
    }
    if (s) {
      mount('#holders', table([
        {key: 'fund', label: 'Fund', render: (h) => '<a class="tk" href="' + fundHref(h.fund) + '?stock=' + encodeURIComponent(id) + '">' + esc(h.fund) + '</a>' +
          (h.listing ? '<span class="sub">as ' + esc(h.listing) + '</span>' : '')},
        {key: 'company', label: 'Company'},
        {key: 'bucket', label: 'Bucket', cls: 'hide-sm', render: (h) => bucket(h.bucket)},
        {key: 'weight', label: 'Weight', num: true, render: (h) => pct(h.weight)},
        {key: 'shares', label: 'Shares', num: true, cls: 'hide-sm', render: (h) => int(h.shares)},
        {key: 'value', label: 'Value', num: true, render: (h) => val(h.value, h.value_est)},
        {key: 'date', label: 'As of', cls: 'hide-sm', render: (h) => shortDay(h.date)},
      ], s.holders, {sort: 'weight'}));
    } else {
      main.querySelector('#holders').innerHTML = '<p class="empty">No fund holds it in its latest file.</p>';
    }
  }

  /* ---------- Funds ---------- */
  async function funds() {
    const [summary, all] = await Promise.all([get('summary.json'), get('funds.json')]);
    page('<h1>The ' + all.length + ' funds</h1><p class="lede">' + summary.companies.length + ' fund companies, sorted into four buckets by the kind of signal they give. ' +
      '"Shares out" is the change in the fund\'s own shares since its previous file: up means money came in.</p>' +
      '<div class="controls"><input type="search" id="q" placeholder="Search funds or companies" aria-label="Search funds">' +
      '<select id="b" aria-label="Bucket"><option value="">All buckets</option>' + summary.buckets.map((b) => '<option>' + b + '</option>').join('') + '</select>' +
      '<label class="check"><input type="checkbox" id="behind"> Only funds behind</label></div>' +
      legend(summary).replace(/<span>Filled.*?<\/span>/, '') + '<div id="list"></div>');
    const cols = [
      {key: 'fund', label: 'Fund', render: (f) => '<a class="tk" href="' + fundHref(f.fund) + '">' + esc(f.fund) + '</a><span class="sub">' + esc(f.name) + '</span>'},
      {key: 'company', label: 'Company'},
      {key: 'bucket', label: 'Bucket', cls: 'hide-sm', render: (f) => bucket(f.bucket)},
      {key: 'net_assets_usd', label: 'Size', num: true, render: (f) => size(f.net_assets_usd, f.size_source)},
      {key: 'shares_change_pct', label: 'Shares out', num: true, render: (f) => f.shares_change_pct == null ? '' :
        '<span class="' + (f.shares_change_pct > 0 ? 'up' : f.shares_change_pct < 0 ? 'down' : '') + '">' + signed(f.shares_change_pct) + '</span>'},
      {key: 'stocks', label: 'Stocks', num: true, cls: 'hide-sm'},
      {key: 'days', label: 'Days of data', num: true, cls: 'hide-sm'},
      {key: 'latest_date', label: 'Latest', cls: 'hide-sm', render: (f) => shortDay(f.latest_date) +
        (f.behind > 2 ? '<span class="sub down">' + f.behind + ' days behind</span>' : '')},
    ];
    const pr = params();
    main.querySelector('#q').value = pr.get('q') || '';
    main.querySelector('#b').value = pr.get('b') || '';
    main.querySelector('#behind').checked = !!pr.get('behind');
    const draw = () => {
      const raw = main.querySelector('#q').value.trim(), t = raw.toLowerCase(), b = main.querySelector('#b').value, behind = main.querySelector('#behind').checked;
      setParams({q: raw, b, behind});
      const rows = all.filter((f) => (!b || f.bucket === b) && (!behind || f.behind > 2) &&
        (!t || f.fund.toLowerCase().includes(t) || f.company.toLowerCase().includes(t) || (f.name || '').toLowerCase().includes(t)));
      if (!rows.length) { main.querySelector('#list').innerHTML = '<p class="empty">' + (behind && !t && !b ? 'Every fund is up to date.' : 'No fund matches. Try a ticker like CHAT, a word like robotics, or a company like Global X.') + '</p>'; return; }
      mount('#list', table(cols, rows, {sort: 'net_assets_usd'}));
    };
    main.querySelector('#q').oninput = draw;
    main.querySelector('#b').onchange = draw;
    main.querySelector('#behind').onchange = draw;
    draw();
  }

  /* ---------- one fund ---------- */
  async function fund(ticker) {
    let f;
    try { f = await get('funds/' + encodeURIComponent(ticker) + '.json'); } catch (e) {
      page('<p class="crumb"><a href="#/funds">Funds</a></p><h1>Fund not found</h1><p class="empty">There is no fund called ' + esc(ticker) + ' in the list. Pick one from <a href="#/funds">the funds page</a>.</p>');
      return;
    }
    const last = f.stats[f.stats.length - 1] || {};
    const stocksHeld = f.holdings.filter((h) => h.type === 'stock').length;
    const method = {reported: 'reported by the fund', derived: 'worked out from size and price', estimated: 'estimated'};
    page('<p class="crumb"><a href="#/funds">Funds</a></p><div class="title-row"><h1>' + esc(f.fund) + '</h1>' + bucket(f.bucket) + '</div>' +
      '<p class="lede">' + (f.name ? esc(f.name) + ', ' : '') + esc(f.company) + '. Holdings as of ' + day(f.latest_date) + ', ' + plural(f.dates.length, 'day') + ' of data so far.</p>' +
      '<ul class="facts">' +
      '<li><span class="v">' + (size(last.net_assets_usd, last.size_source) || 'n/a') + '</span><span class="k">fund size' + (sizeNote[last.size_source] ? ', worked out' : '') + '</span></li>' +
      '<li><span class="v">' + (int(last.shares_outstanding) || 'n/a') + '</span><span class="k">shares out' + (last.method ? ', ' + method[last.method] : '') + '</span></li>' +
      (last.nav ? '<li><span class="v">$' + last.nav.toFixed(2) + '</span><span class="k">price per share (NAV)</span></li>' : '') +
      '<li><span class="v">' + stocksHeld + '</span><span class="k">stocks held</span></li></ul>' +
      '<h2>Performance against SPY and QQQ</h2><p class="note"><a href="#/compare?f=' + encodeURIComponent(f.fund) + '">Compare with other funds</a></p><div id="pctl"></div><div id="perf"></div><p class="note" id="perfnote"></p>' +
      '<h2>Holding history</h2><div class="controls"><select id="hs" aria-label="Stock"></select><span id="hm"></span></div><div id="hist"></div>' +
      '<h2>Recent changes</h2><div id="changes"></div><h2>Holdings</h2><div id="holdings"></div>' +
      '<h2>Size over time</h2><div id="stats"></div>');
    const pr = params();
    const [perf, hist] = await Promise.all([get('perf.json'), get('history/' + encodeURIComponent(ticker) + '.json')]);
    let period = pr.get('period') || 'all';
    const drawPerf = () => perfChart(main.querySelector('#perf'), perf, [f.fund], period, main.querySelector('#perfnote'));
    main.querySelector('#pctl').appendChild(periodButtons(period, (k) => { period = k; setParams({stock: pr.get('stock'), period: k === 'all' ? '' : k}); drawPerf(); }));
    drawPerf();
    // Holding history: pick a stock, see its weight, shares or value day by day.
    const latestIdx = hist.dates.length - 1;
    const opts = Object.entries(hist.stocks).sort((a, b) => ((b[1].w[latestIdx] || 0) - (a[1].w[latestIdx] || 0)) || a[1].name.localeCompare(b[1].name));
    const sel = main.querySelector('#hs');
    sel.innerHTML = opts.map(([id, st]) => '<option value="' + esc(id) + '">' + esc((st.ticker ? tk(st.ticker) + ', ' : '') + st.name) +
      (st.w[latestIdx] == null ? ' (sold)' : '') + '</option>').join('');
    if (pr.get('stock') && hist.stocks[pr.get('stock')]) sel.value = pr.get('stock');
    let measure = 'w';
    const measures = [['w', 'Weight'], ['s', 'Shares'], ['v', 'Value']];
    const mwrap = main.querySelector('#hm');
    mwrap.className = 'periods';
    measures.forEach(([k, label]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === measure);
      b.onclick = () => { measure = k; mwrap.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); drawHist(); };
      mwrap.appendChild(b);
    });
    const drawHist = () => {
      const st = hist.stocks[sel.value];
      if (!st) { main.querySelector('#hist').innerHTML = '<p class="empty">No stocks saved for this fund yet.</p>'; return; }
      setParams({stock: sel.value, period: period === 'all' ? '' : period});
      const fmtH = measure === 'w' ? (v) => v.toFixed(2) + '%' : measure === 's' ? (v) => int(v) : (v) => money(v);
      lineChart(main.querySelector('#hist'), [{name: (st.ticker ? tk(st.ticker) : st.name), color: FUND_COLORS[0],
        points: hist.dates.map((d, i) => [d, st[measure][i]])}], {fmt: fmtH, label: st.name + ' in ' + f.fund,
        empty: 'This history builds up one day at a time: ' + plural(hist.dates.length, 'day') + ' so far. ' +
          (st[measure][latestIdx] != null ? 'Latest: ' + fmtH(st[measure][latestIdx]) + '.' : '')});
    };
    sel.onchange = drawHist;
    drawHist();
    const changed = f.changes.filter((c) => c.added.length + c.raised.length + c.cut.length + c.sold.length);
    if (changed.length) {
      const list = (items) => '<span class="moves">' + items.map((it) => '<a href="' + stockHref(it.id) + '" title="' + esc(it.name) + '">' + esc(tkOrName(it)) +
        '</a>' + (it.change_pct != null ? '<span class="pct">' + signed(it.change_pct, 0) + '</span>' : '')).join('') + '</span>';
      mount('#changes', table([
        {key: 'date', label: 'Date', render: (c) => day(c.date)},
        {key: 'added', label: 'Added', noSort: true, render: (c) => list(c.added)},
        {key: 'raised', label: 'Bought more', noSort: true, render: (c) => list(c.raised)},
        {key: 'cut', label: 'Sold some', noSort: true, render: (c) => list(c.cut)},
        {key: 'sold', label: 'Sold out', noSort: true, render: (c) => list(c.sold)},
      ], changed, {sort: 'date'}));
    } else {
      main.querySelector('#changes').innerHTML = '<p class="empty">' + (f.changes.length ? 'No adds, sales or big changes in the days saved so far.' : 'Changes show up once this fund has two days of holdings.') + '</p>';
    }
    const word = {stock: 'Stock', cash: 'Cash', money_market: 'Money market', swap: 'Swap', future: 'Future', option: 'Option', bond: 'Bond', fund: 'Fund', other: 'Other'};
    mount('#holdings', table([
      {key: 'name', label: 'Holding', render: (h) => (h.type === 'stock' && h.id ? '<a href="' + stockHref(h.company_id || h.id) + '"><span class="tk">' + esc(tk(h.ticker)) + '</span></a>' : '<span class="tk">' + esc(tk(h.ticker)) + '</span>') +
        '<span class="sub">' + esc(h.name) + (h.restricted ? ' (private)' : '') + '</span>'},
      {key: 'type', label: 'Type', cls: 'hide-sm', render: (h) => word[h.type] || esc(h.type)},
      {key: 'weight', label: 'Weight', num: true, render: (h) => pct(h.weight)},
      {key: 'shares', label: 'Shares', num: true, cls: 'hide-sm', render: (h) => int(h.shares)},
      {key: 'value', label: 'Value', num: true, render: (h) => val(h.value, h.value_est)},
      {key: 'price', label: 'Price', num: true, cls: 'hide-sm', render: (h) => h.type === 'stock' ? price(h.price) : ''},
    ], f.holdings, {sort: 'weight'}));
    const rows = f.stats.map((s, i) => {
      const prev = f.stats[i - 1];
      return Object.assign({}, s, {change: prev && prev.shares_outstanding && s.shares_outstanding ? (s.shares_outstanding / prev.shares_outstanding - 1) * 100 : null});
    });
    if (rows.length) {
      mount('#stats', table([
        {key: 'date', label: 'Date', render: (s) => day(s.date)},
        {key: 'shares_outstanding', label: 'Shares out', num: true, render: (s) => int(s.shares_outstanding)},
        {key: 'change', label: 'Change', num: true, render: (s) => s.change == null ? '' : '<span class="' + (s.change > 0 ? 'up' : s.change < 0 ? 'down' : '') + '">' + signed(s.change, 2) + '</span>'},
        {key: 'net_assets_usd', label: 'Size', num: true, render: (s) => size(s.net_assets_usd, s.size_source)},
        {key: 'nav', label: 'NAV', num: true, cls: 'hide-sm', render: (s) => s.nav ? '$' + s.nav.toFixed(2) : ''},
      ], rows, {sort: 'date'}));
    } else {
      main.querySelector('#stats').innerHTML = '<p class="empty">No size data saved for this fund yet.</p>';
    }
  }

  /* ---------- Compare ---------- */
  async function compare() {
    const [perf, fundsAll] = await Promise.all([get('perf.json'), get('funds.json')]);
    const pr = params();
    let chosen = (pr.get('f') || 'CHAT').split(',').filter((t) => perf.funds[t]).slice(0, 5);
    let period = pr.get('period') || 'all';
    page('<h1>Compare funds with SPY and QQQ</h1><p class="lede">Pick up to five funds. Every line is the change in price from the first day of the period, so they all start at 0%.</p>' +
      '<div class="controls"><input type="search" id="add" list="fundlist" placeholder="Add a fund, e.g. AIQ or robotics" aria-label="Add a fund">' +
      '<datalist id="fundlist">' + fundsAll.map((f) => '<option value="' + esc(f.fund) + '">' + esc(f.name || f.company) + '</option>').join('') + '</datalist>' +
      '<span id="chips" class="chips"></span></div><div id="pctl"></div><div id="perf"></div><p class="note" id="perfnote"></p>');
    const draw = () => {
      setParams({f: chosen.join(','), period: period === 'all' ? '' : period});
      main.querySelector('#chips').innerHTML = chosen.map((t, i) => '<button type="button" class="chip" data-t="' + esc(t) + '" title="Remove ' + esc(t) + '">' +
        '<i style="background:' + FUND_COLORS[i] + '"></i>' + esc(t) + ' <span aria-hidden="true">&times;</span></button>').join('');
      main.querySelectorAll('.chip').forEach((c) => { c.onclick = () => { chosen = chosen.filter((t) => t !== c.dataset.t); draw(); }; });
      if (!chosen.length) { main.querySelector('#perf').innerHTML = '<p class="empty">Add a fund above to see it against SPY and QQQ.</p>'; return; }
      perfChart(main.querySelector('#perf'), perf, chosen, period, main.querySelector('#perfnote'));
    };
    const add = main.querySelector('#add');
    const tryAdd = () => {
      const v = add.value.trim().toUpperCase();
      const hit = perf.funds[v] ? v : (fundsAll.find((f) => (f.name || '').toUpperCase().includes(v) && perf.funds[f.fund]) || {}).fund;
      if (!v) return;
      if (!hit) { add.setCustomValidity('No fund matches ' + add.value); add.reportValidity(); return; }
      add.setCustomValidity('');
      if (!chosen.includes(hit)) chosen = chosen.concat(hit).slice(-5);
      add.value = ''; draw();
    };
    add.onchange = tryAdd;
    add.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); tryAdd(); } };
    main.querySelector('#pctl').appendChild(periodButtons(period, (k) => { period = k; draw(); }));
    draw();
  }

  /* ---------- How it works ---------- */
  async function about() {
    const summary = await get('summary.json');
    const r = summary.rules;
    page('<h1>How this works</h1><div class="prose">' +
      '<p>Many fund companies post every holding of their ETFs on their websites each day. This site collects those files for ' + summary.funds +
      ' AI and theme ETFs from ' + summary.companies.length + ' fund companies every weekday and compares each day with the one before. No AI is used anywhere in the daily process: it is plain scripts and simple math.</p>' +
      '<h2>Why overlap matters</h2><p>One fund changing its mind means little. When several different fund companies buy into the same stock around the same time, something real is probably happening. That is the signal this site looks for.</p>' +
      '<h2>The four buckets</h2><ul>' +
      '<li>' + bucket('Scout') + ': niche specialists, usually first to a new theme.</li>' +
      '<li>' + bucket('Picker') + ': managers choosing stocks by judgment. Shows conviction.</li>' +
      '<li>' + bucket('Hybrid') + ': a mix of picked and rules-based funds.</li>' +
      '<li>' + bucket('Confirmer') + ': big rules-based or mainstream funds. Shows when a theme has gone mainstream.</li></ul>' +
      '<h2>What counts as buying and selling</h2><ul>' +
      '<li><strong>Added:</strong> in today\'s file, not in the fund\'s previous one. <strong>Sold out:</strong> the reverse.</li>' +
      '<li><strong>Bought more / sold some:</strong> the fund\'s share count of the stock moved ' + r.move_pct + '% or more beyond the fund\'s own move that day. ETFs grow and shrink as investors buy and sell them, which moves every holding by the same amount; that part is taken out so it doesn\'t look like buying or selling.</li>' +
      '<li>Prices moving don\'t count: changes are measured in shares, not dollars.</li></ul>' +
      '<h2>Alerts</h2><p>Over the last ' + r.window + ' collection days, the site counts the different fund companies that added or bought more of each stock. ' +
      r.watch_at + ' or more is on the watch list. ' + r.alert_at + ' or more, with at least one Scout or Picker among them, is an alert. When only index funds (Hybrids and Confirmers) are moving, it is labeled "Index funds only", because index funds often rebalance on the same day.</p>' +
      '<h2>Same company, different listings</h2><p>Some companies trade in more than one place: TSMC in New York (TSM) and Taiwan (2330), Alibaba in New York and Hong Kong, many Chinese companies in Hong Kong and Shanghai or Shenzhen. These are counted as one company. The list is kept by hand in the project.</p>' +
      '<h2>Estimated numbers</h2><p>Numbers with a dotted underline are worked out, not reported. State Street\'s files have no dollar value per holding, so it is the holding\'s weight times the fund\'s size. A few funds don\'t report their total size, so it is shares out times price per share, or the holdings added up. Holdings shown at $0 are ones the fund itself values at zero, such as Russian stocks since the 2022 sanctions.</p>' +
      '<h2>Where the data comes from</h2><p>Each fund company\'s own public holdings files. For WisdomTree, Global X, Invesco and Neuberger Berman, whose sites turn away automated downloads, the files are read in an ordinary web browser. Fund names come from the Nasdaq symbol directory. Stock codes are matched with OpenFIGI, a free public lookup.</p>' +
      '<p class="note">Research data, not investment advice. Everything is in the <a href="https://github.com/kalebwolfgang/ai-fund-tracker">project on GitHub</a>.</p></div>');
  }

  /* ---------- router ---------- */
  async function route() {
    const parts = location.hash.split('?')[0].replace(/^#\/?/, '').split('/');
    const name = parts[0] || 'overlap', arg = decodeURIComponent(parts.slice(1).join('/'));
    const nav = {overlap: 'overlap', changes: 'changes', stocks: 'stocks', stock: 'stocks', funds: 'funds', fund: 'funds', compare: 'compare', about: 'about'}[name] || 'overlap';
    document.querySelectorAll('nav a').forEach((a) => { if (a.dataset.nav === nav) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    try {
      if (name === 'changes') await changes();
      else if (name === 'stocks') await stocks();
      else if (name === 'stock') await stock(arg);
      else if (name === 'funds') await funds();
      else if (name === 'fund') await fund(arg);
      else if (name === 'about') await about();
      else if (name === 'compare') await compare();
      else await overlap();
    } catch (e) {
      page('<h1>The data did not load</h1><p class="empty">' + esc(e.message) + '. Reload the page; if it keeps happening, the last daily run may still be saving.</p>');
    }
  }
  get('summary.json').then((s) => {
    document.getElementById('asof').textContent = 'Holdings through ' + day(s.latest_date) + ', ' + s.funds + ' funds';
  }).catch(() => {});
  window.addEventListener('hashchange', route);
  route();
})();
