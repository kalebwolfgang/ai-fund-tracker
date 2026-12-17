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
  // A bucket's colored square with other text next to it (a company name), or alone.
  const bucketMark = (b, text) => '<span class="bk b-' + esc(b) + '"' + (text ? '' : ' title="' + esc(b) + '"') + '>' + esc(text || '') + '</span>';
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
      summary.rules.move_pct + '% or more beyond the fund\'s own growth or shrinking that day. &#8645; marks a move against the flow: buying while money left the fund, or selling while it came in.</p>' +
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
      esc(tkOrName(it)) + '</a>' + (it.change_pct != null ? '<span class="pct">' + signed(it.change_pct, 0) + '</span>' : '') +
      (it.against_flow ? '<span class="pct" title="Against the flow: the fund did this while money was moving the other way, a strong sign it was a choice">&#8645;</span>' : '')).join('') + '</span>';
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
        {key: 'fund_move_pct', label: 'Fund grew', num: true, cls: 'hide-sm', render: (x) => '<span class="' + (x.fund_move_pct > 0 ? 'up' : x.fund_move_pct < 0 ? 'down' : '') + '">' + signed(x.fund_move_pct) + '</span>' +
          (x.flow_pct != null ? '<span class="sub">money ' + signed(x.flow_pct) + '</span>' : '') +
          (x.broad_change_pct ? '<span class="sub" title="Every holding moved together by more than the money in or out explains">whole fund ' + signed(x.broad_change_pct) + '</span>' : '') +
          (x.rebalance ? '<span class="sub" title="A quarter or more of the holdings changed: usually a scheduled rebalance">rebalance</span>' : '') +
          (x.review_window ? '<span class="sub" title="' + esc(x.review_window) + '">index review week</span>' : '') +
          ((x.splits || []).length ? '<span class="sub" title="Stock splits, not trades">splits: ' + x.splits.map((s) => esc(tkOrName(s))).join(', ') + '</span>' : '')},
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
        (s.price ? '<li><span class="v">' + price(s.price) + '</span><span class="k">price in the latest files</span></li>' : '') +
        '<li><span class="v">' + pct(s.index_weight, 2) + '</span><span class="k">average weight in index funds</span></li>' +
        (s.owned_pct != null ? '<li><span class="v">' + pct(s.owned_pct, 2) + '</span><span class="k">of the company owned by these funds</span></li>' : '')
        : '<li><span class="v">0</span><span class="k">funds hold it now</span></li>') +
      '</ul>' +
      (s && s.listings.length ? '<p class="note">Also held as ' + s.listings.map(esc).join(', ') + ' (other listings of the same company, counted together here).</p>' : '') +
      '<p>' + strip(summary, alert ? alert.companies : (s ? s.moved_in : []), heldBy, 'in') + '</p>' + legend(summary) +
      (s && s.outflow_share >= 25 ? '<p class="notice">' + pct(s.outflow_share, 0) + ' of the tracked dollars in this stock sit in funds that shrank 5% or more over their last 5 files. If they keep shrinking, they sell it. <a href="#/signals?tab=crowding">More on crowding</a></p>' : '') +
      '<h2>Recent moves</h2><div id="moves"></div><h2>Who holds it</h2><div id="holders"></div>' +
      (s ? '<h2>Who got there first</h2><p class="note">The first day each company held it. "From the start" means it already held it when tracking began, so the real first day is earlier. <a href="#/signals">More signals</a></p><div id="first"></div>' : '') +
      (s && s.neighbors.length ? '<h2>Often held with</h2><p class="note">Stocks whose Scout, Picker and Hybrid owners overlap most with this one\'s, allowing for how widely each is held. Stocks with shared owners tend to move together, especially when those funds see money leave.</p><p class="moves">' +
        s.neighbors.map(([j, n, t]) => '<a href="' + stockHref(j) + '">' + esc(tk(t)) + '</a><span class="pct">' + n + ' shared</span>').join('') + '</p>' : '') +
      '<div id="marks"></div>');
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
    if (s) {
      mount('#first', table([
        {key: 'c', label: 'Company', render: (r) => bucketMark(r[1], r[0])},
        {key: 'd', label: 'First held', sortValue: (r) => r[2], render: (r) => r[3] ? '<span class="sub" style="display:inline">From the start (' + shortDay(r[2]) + ')</span>' : day(r[2])},
      ], s.first_seen.map((r) => Object.assign(r, {c: r[0], d: r[2]})), {sort: 'd', dir: 1}));
    }
    const marks = await get('signals/marks.json');
    const grp = marks.groups.find((g) => g.id === id);
    if (grp) {
      main.querySelector('#marks').innerHTML = '<h2>Private share prices</h2><p class="note">What each company says one of its private or locked-up shares is worth: reported value divided by shares.' +
        (grp.public_price ? ' "Against public price" compares with the listed shares.' : '') + ' <a href="#/signals?tab=marks">All private company prices</a></p><div id="mk"></div><div id="mkc"></div>';
      mount('#mk', table([
        {key: 'company', label: 'Company', render: (l) => esc(l.company) + '<span class="sub"><a href="' + fundHref(l.fund) + '">' + esc(l.fund) + '</a></span>'},
        {key: 'line', label: 'Shares held as', render: (l) => '<span class="sub" style="display:inline">' + esc(l.line) + '</span>'},
        {key: 'price', label: 'Price per share', num: true, render: (l) => price(l.price)},
        {key: 'last_change', label: 'Last changed', render: (l) => l.change_pct == null ? '<span class="sub">not since tracking began</span>' : shortDay(l.last_change) + ' ' + upDown(l.change_pct)},
        {key: 'vs_public_pct', label: 'Against public price', num: true, render: (l) => upDown(l.vs_public_pct)},
      ], grp.lines, {sort: 'price'}));
      // one line per company first, so different companies' prices can be compared
      const byComp = [], rest = [];
      grp.lines.forEach((l) => (byComp.some((x) => x.company === l.company) ? rest : byComp).push(l));
      const lines = byComp.concat(rest).slice(0, 5);
      lineChart(main.querySelector('#mkc'), lines.map((l, i) => ({name: l.company + ', ' + l.line.slice(0, 30), short: l.company, color: FUND_COLORS[i], points: l.points})),
        {fmt: (v) => price(v), label: 'Private share prices for ' + grp.name, empty: 'The price chart starts once two days are saved.'});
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
      '<li><span class="v">' + stocksHeld + '</span><span class="k">stocks held</span></li>' +
      (f.flow_5d_pct != null ? '<li><span class="v ' + (f.flow_5d_pct > 0 ? 'up' : f.flow_5d_pct < 0 ? 'down' : '') + '">' + signed(f.flow_5d_pct, 1) + '</span><span class="k">shares out, last 5 files</span></li>' : '') +
      (f.style && f.style.active_share != null ? '<li><span class="v">' + pct(f.style.active_share, 0) + '</span><span class="k">active share</span></li>' : '') +
      (f.trading && f.trading.length && f.trading[f.trading.length - 1][1] != null ? '<li><span class="v">' + signed(f.trading[f.trading.length - 1][1], 2) +
        '</span><span class="k">premium or discount to NAV, ' + shortDay(f.trading[f.trading.length - 1][0]) + '</span></li>' : '') +
      '</ul>' + (f.theme ? '<p class="note">Theme: ' + esc(f.theme) + '</p>' : '') +
      '<h2>Performance against SPY and QQQ</h2><p class="note"><a href="#/compare?f=' + encodeURIComponent(f.fund) + '">Compare with other funds</a></p><div id="pctl"></div><div id="perf"></div><p class="note" id="perfnote"></p>' +
      '<h2>Holding history</h2><div class="controls"><select id="hs" aria-label="Stock"></select><span id="hm"></span></div><div id="hist"></div>' +
      '<h2>Recent changes</h2><div id="changes"></div>' +
      '<h2>Biggest bets against the index funds</h2><p class="note">Holdings of 1% or more, by how much bigger the fund\'s weight is than the index funds\' average. <a href="#/signals?tab=bets">Shared big bets</a></p><div id="tilts"></div>' +
      '<h2>Style</h2><div id="style"></div><h2>Holdings</h2><div id="holdings"></div>' +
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
    if (f.tilts && f.tilts.length) {
      mount('#tilts', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'weight', label: 'Weight here', num: true, render: (t) => pct(t.weight)},
        {key: 'index_weight', label: 'Index funds', num: true, render: (t) => pct(t.index_weight)},
        {key: 'tilt', label: 'Difference', num: true, render: (t) => signed(t.tilt, 2).replace('%', ' pts')},
      ], f.tilts, {sort: 'tilt'}));
    } else main.querySelector('#tilts').innerHTML = '<p class="empty">No holding of 1% or more.</p>';
    const sty = f.style;
    main.querySelector('#style').innerHTML = sty ? '<ul class="facts">' +
      '<li><span class="v">' + pct(sty.top10_pct, 0) + '</span><span class="k">in the top 10 holdings</span></li>' +
      '<li><span class="v">' + (sty.turnover_20d_pct == null ? 'n/a' : pct(sty.turnover_20d_pct, 0)) + '</span><span class="k">turnover, 20 days</span></li>' +
      '<li><span class="v">' + (sty.median_days_held == null ? 'n/a' : sty.median_days_held) + '</span><span class="k">typical days held</span></li></ul>' +
      (sty.countries.length ? '<p class="note">Countries: ' + sty.countries.map(([c, w]) => esc(c) + ' ' + pct(w, 0)).join(', ') + '. <a href="#/signals?tab=styles">Compare fund styles</a></p>' : '') : '';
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


  /* ---------- Signals ---------- */
  const TABS = [
    ['first', 'Who got there first'], ['bets', 'Shared big bets'], ['herding', 'Herding'], ['exits', 'Exits'],
    ['marks', 'Private company prices'], ['flows', 'Money flows'], ['launches', 'New theme funds'],
    ['newbuys', 'New buys scorecard'], ['crowding', 'Crowding'], ['styles', 'Fund styles'], ['health', 'Data health'],
  ];
  const stockCell = (s) => '<a href="' + stockHref(s.id) + '"><span class="tk">' + esc(tk(s.ticker) || (s.name || '').slice(0, 24)) + '</span></a><span class="sub">' + esc(s.name) + '</span>';
  const upDown = (v, d = 1) => v == null ? '' : '<span class="' + (v > 0 ? 'up' : v < 0 ? 'down' : '') + '">' + signed(v, d) + '</span>';
  const companyList = (xs) => '<span class="sub">' + xs.map(esc).join(', ') + '</span>';
  function tabButtons(current, onPick) {
    const wrap = document.createElement('div');
    wrap.className = 'periods tabs'; wrap.setAttribute('role', 'group'); wrap.setAttribute('aria-label', 'Signal');
    TABS.forEach(([k, label]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === current);
      b.onclick = () => { wrap.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); onPick(k); };
      wrap.appendChild(b);
    });
    return wrap;
  }
  async function signals() {
    const summary = await get('summary.json');
    let tab = params().get('tab') || 'first';
    if (!TABS.some((t) => t[0] === tab)) tab = 'first';
    page('<h1>Signals</h1><p class="lede">Ten ways of reading the same daily files. Most of these get sharper as days of data build up: tracking began ' +
      day(summary.dates[0]) + ', so anything a fund already held then counts as "held from the start", not as a new move.</p><div id="tabs"></div><div id="tab"></div>');
    main.querySelector('#tabs').appendChild(tabButtons(tab, (k) => { tab = k; setParams({tab: k}); draw(); }));
    const draw = async () => {
      const box = main.querySelector('#tab');
      box.innerHTML = '<p class="loading">Loading.</p>';
      try { await SIGNAL[tab](box, summary); } catch (e) { box.innerHTML = '<p class="empty">' + esc(e.message) + '</p>'; }
    };
    draw();
  }
  const firstCell = (f) => f ? (f.from_start ? '<span class="sub">held from the start</span>' : day(f.date)) : '';
  const SIGNAL = {
    async health(box) {
      const h = await get('signals/health.json');
      const word = {ok: '<span class="up">OK</span>', warning: '<span class="lvl watch">Check</span>', error: '<span class="down">Error</span>',
        late: '<span class="down">Late</span>', repeat: '<span class="lvl watch">Repeat</span>'};
      box.innerHTML = '<p class="lede">How the data itself is doing. Expected days come from the New York Stock Exchange calendar. ' +
        'Checks look at each fund\'s newest file: weights adding up to about 100%, shares times price matching value, price per share times shares out matching fund size, repeated lines, and big jumps in the number of stocks. ' +
        'A "repeat" is a company posting a file identical to an earlier one. Nothing is changed or deleted here; problems are only listed.</p>' +
        '<h2>Sources</h2><div id="s"></div><h2>Funds with missing days or checks to look at</h2><div id="f"></div>' +
        '<h2>Index review weeks</h2><p class="note">Index funds rebalance around these dates, so their changes here are labeled and left out of herding. ' +
        'Quarterly reviews are added automatically; other dates are kept by hand in <code>index_calendar.csv</code>.</p><div id="w"></div>';
      mount('#s', table([
        {key: 'company', label: 'Company', render: (r) => bucketMark(r.bucket, r.company) + '<span class="sub">' + esc(r.via) + ', ' + plural(r.funds, 'fund') + '</span>'},
        {key: 'status', label: 'Status', render: (r) => (word[r.status] || esc(r.status)) + (r.last_error ? '<span class="sub">' + esc(r.last_error.slice(0, 120)) + '</span>' : '')},
        {key: 'latest', label: 'Newest holdings', render: (r) => day(r.latest) + (r.behind ? '<span class="sub down">' + plural(r.behind, 'day') + ' behind</span>' : '')},
        {key: 'missing_days', label: 'Missing days', num: true},
        {key: 'flags', label: 'Checks', num: true},
        {key: 'last_run', label: 'Last run', cls: 'hide-sm', render: (r) => esc(r.last_run || '')},
      ], h.sources, {sort: 'company', dir: 1}));
      const bad = h.funds.filter((f) => f.missing.length || f.checks.length);
      if (bad.length) mount('#f', table([
        {key: 'fund', label: 'Fund', render: (f) => '<a class="tk" href="' + fundHref(f.fund) + '">' + esc(f.fund) + '</a><span class="sub">' + esc(f.company) + '</span>'},
        {key: 'missing', label: 'Missing days', sortValue: (f) => f.missing.length, render: (f) => f.missing.length ? plural(f.missing.length, 'day') + '<span class="sub">' + f.missing.slice(-4).map(shortDay).join(', ') + '</span>' : ''},
        {key: 'checks', label: 'Checks', sortValue: (f) => f.checks.length, render: (f) => f.checks.map(esc).join('<br>')},
      ], bad, {sort: 'missing'})); else box.querySelector('#f').innerHTML = '<p class="empty">Every fund has every expected day and passes every check.</p>';
      const cal = h.calendar.map((c) => ({date: c.effective, why: c.index + (c.note ? ': ' + c.note : '')}));
      mount('#w', table([
        {key: 'date', label: 'Date', render: (r) => day(r.date)},
        {key: 'why', label: 'Why'},
      ], cal.concat(h.review_days.filter((r) => !cal.some((c) => c.date === r.date))).slice(-40), {sort: 'date'}));
    },
    async first(box) {
      const rows = await get('signals/diffusion.json');
      const notYet = rows.filter((r) => r.status === 'not_confirmed'), arrived = rows.filter((r) => r.status === 'confirmed');
      box.innerHTML = '<p class="lede">The idea behind this site, measured: Scouts and Pickers tend to buy a stock before the index funds (Confirmers) do. ' +
        'The first list is stocks 3 or more Scout and Picker companies hold that no index fund holds yet. The second is stocks where an index fund arrived after a Scout or Picker, and how long that took. ' +
        'Index funds mostly add stocks on scheduled review dates, so read the wait as "how early", not as a trade.</p>' +
        '<h2>Not in any index fund yet</h2><div id="a"></div><h2>Index funds arrived during tracking</h2><div id="b"></div>';
      const ret = {key: 'return_pct', label: 'Price change since', num: true, render: (r) => upDown(r.return_pct) + (r.spy_pct != null ? '<span class="sub">SPY ' + signed(r.spy_pct, 1) + '</span>' : '')};
      if (notYet.length) mount('#a', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'lead', label: 'Scout and Picker companies', num: true},
        {key: 'mix', label: 'Who holds it', noSort: true, render: (r) => [['Scout', r.scouts], ['Picker', r.pickers], ['Hybrid', r.hybrids]].filter((x) => x[1]).map((x) => bucket(x[0]) + ' ' + x[1]).join(' ')},
        {key: 'first', label: 'First Scout or Picker', sortValue: (r) => (r.firsts.Scout || r.firsts.Picker || {}).date, render: (r) => firstCell([r.firsts.Scout, r.firsts.Picker].filter(Boolean).sort((a, b) => a.date.localeCompare(b.date))[0])},
        ret,
      ], notYet, {sort: 'lead', page: 50})); else box.querySelector('#a').innerHTML = '<p class="empty">No stock fits yet.</p>';
      if (arrived.length) mount('#b', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'lead_first', label: 'First Scout or Picker', noSort: true, render: (r) => firstCell([r.firsts.Scout, r.firsts.Picker].filter(Boolean).sort((a, b) => a.date.localeCompare(b.date))[0])},
        {key: 'conf', label: 'First index fund', noSort: true, render: (r) => firstCell(r.firsts.Confirmer)},
        {key: 'lag_days', label: 'Days between', num: true},
        ret,
      ], arrived, {sort: 'lag_days'})); else box.querySelector('#b').innerHTML = '<p class="empty">None yet. This fills in as index funds add stocks the Scouts and Pickers already hold.</p>';
    },
    async bets(box) {
      const rows = await get('signals/conviction.json');
      box.innerHTML = '<p class="lede">A fund\'s biggest bets are the stocks it holds far more of than the index funds do on average. ' +
        'Research finds a manager\'s top bets do better than the rest of their portfolio. These are stocks that are a top-3 bet in funds from 2 or more different companies. ' +
        'Each fund\'s own top bets are on its fund page.</p><div id="a"></div>';
      if (!rows.length) { box.querySelector('#a').innerHTML = '<p class="empty">No shared top bets right now.</p>'; return; }
      mount('#a', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'companies', label: 'Companies', num: true, sortValue: (r) => r.companies.length, render: (r) => r.companies.length},
        {key: 'funds', label: 'Top bet in', noSort: true, render: (r) => '<span class="moves">' + r.funds.map((f) => '<a href="' + fundHref(f.fund) + '">' + esc(f.fund) + '</a><span class="pct">' + pct(f.weight, 1) + '</span>').join('') + '</span>'},
        {key: 'avg_weight', label: 'Average weight', num: true, render: (r) => pct(r.avg_weight, 1)},
        {key: 'index_weight', label: 'Index funds\' weight', num: true, render: (r) => pct(r.index_weight, 2)},
      ], rows, {sort: 'companies', page: 50}));
    },
    async herding(box, summary) {
      const h = await get('signals/herding.json');
      let w = params().get('w') === '20' ? 'long' : 'short';
      box.innerHTML = '<p class="lede">Counting companies that buy a stock can mislead on a busy day when everyone is buying everything. ' +
        'This score compares each stock with the usual mix of buyers and sellers, and subtracts what chance alone would give. ' +
        'Only trades a manager chose count: money moving in or out of a fund and rebalance days are left out. Each company counts once, however many funds it runs. ' +
        'Research finds stocks that many funds buy together beat the ones they sell together over the next six months, though some herds reverse.</p><div id="wctl"></div><p class="note" id="share"></p><div id="a"></div>';
      const ctl = document.createElement('div'); ctl.className = 'periods';
      [['short', 'Last 5 days'], ['long', 'Last 20 days']].forEach(([k, label]) => {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === w);
        b.onclick = () => { w = k; ctl.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); setParams({tab: 'herding', w: k === 'long' ? '20' : ''}); go(); };
        ctl.appendChild(b);
      });
      box.querySelector('#wctl').appendChild(ctl);
      const go = () => {
        const d = h[w];
        box.querySelector('#share').textContent = d.buy_share == null ? '' : 'Across all stocks, ' + Math.round(d.buy_share * 100) + '% of company moves in this window were buys.';
        if (!d.rows.length) { box.querySelector('#a').innerHTML = '<p class="empty">No stock had 3 or more companies trading it in this window yet. This fills in as days add up.</p>'; return; }
        mount('#a', table([
          {key: 'name', label: 'Stock', render: stockCell},
          {key: 'side', label: 'Herd', render: (r) => r.side === 'buy' ? '<span class="up">Buying</span>' : '<span class="down">Selling</span>'},
          {key: 'herding', label: 'Score', num: true, render: (r) => r.herding.toFixed(2)},
          {key: 'buyers', label: 'Buyers', num: true, render: (r) => r.buyers + companyList(r.buyer_companies)},
          {key: 'sellers', label: 'Sellers', num: true, render: (r) => r.sellers + companyList(r.seller_companies)},
        ], d.rows, {sort: 'herding'}));
      };
      go();
    },
    async exits(box) {
      const rows = await get('signals/exits.json');
      box.innerHTML = '<p class="lede">The opposite of the overlap page: stocks that 2 or more companies dropped completely, from every fund they run, in the last 10 collection days.</p><div id="a"></div>';
      if (!rows.length) { box.querySelector('#a').innerHTML = '<p class="empty">No stock was dropped by 2 or more companies in the last 10 collection days.</p>'; return; }
      mount('#a', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'count', label: 'Companies', num: true},
        {key: 'companies', label: 'Who dropped it', noSort: true, render: (r) => r.companies.map((c) => bucketMark(c.bucket, c.company) + ' <span class="sub" style="display:inline">' + shortDay(c.date) + '</span>').join('<br>')},
      ], rows, {sort: 'count'}));
    },
    async marks(box) {
      const m = await get('signals/marks.json');
      box.innerHTML = '<p class="lede">Funds that own a private company have to put a price on it, and each fund company decides its own. ' +
        'Price per share here is the value a fund reports divided by its share count. Different companies often disagree by 10% or more, and some leave a price unchanged for months. ' +
        'For companies that have since listed, such as Anthropic, the last column compares the locked-up shares with the public price. Share classes can differ, so compare lines with care.</p>' +
        '<h2>Price changes</h2><div id="feed"></div><h2>By company</h2><div id="groups"></div>';
      if (m.feed.length) mount('#feed', table([
        {key: 'date', label: 'Date', render: (r) => day(r.date)},
        {key: 'name', label: 'Company held', render: stockCell},
        {key: 'company', label: 'Marked by', render: (r) => esc(r.company) + '<span class="sub">' + esc(r.line) + '</span>'},
        {key: 'before', label: 'Before', num: true, render: (r) => price(r.before)},
        {key: 'after', label: 'After', num: true, render: (r) => price(r.after)},
        {key: 'change_pct', label: 'Change', num: true, render: (r) => upDown(r.change_pct)},
      ], m.feed, {sort: 'date', page: 20}));
      else box.querySelector('#feed').innerHTML = '<p class="empty">No fund has changed a private price since tracking began.</p>';
      const g = box.querySelector('#groups');
      m.groups.forEach((grp, i) => {
        const sec = document.createElement(grp.companies.length > 1 ? 'section' : 'details');
        const head = '<a href="' + stockHref(grp.id) + '">' + esc(grp.name) + '</a> <span class="note">' + plural(grp.companies.length, 'company', 'companies') +
          (grp.high > grp.low ? ', prices ' + price(grp.low) + ' to ' + price(grp.high) + ' (' + Math.round((grp.high / grp.low - 1) * 100) + '% apart)' : '') + '</span>';
        sec.innerHTML = (grp.companies.length > 1 ? '<h3>' + head + '</h3>' : '<summary>' + head + '</summary>') + '<div class="m' + i + '"></div>';
        g.appendChild(sec);
        sec.querySelector('.m' + i).appendChild(table([
          {key: 'company', label: 'Company', render: (l) => esc(l.company) + '<span class="sub"><a href="' + fundHref(l.fund) + '">' + esc(l.fund) + '</a></span>'},
          {key: 'line', label: 'Shares held as', render: (l) => '<span class="sub" style="display:inline">' + esc(l.line) + '</span>'},
          {key: 'price', label: 'Price per share', num: true, render: (l) => price(l.price)},
          {key: 'last_change', label: 'Last changed', render: (l) => l.change_pct == null ? '<span class="sub">not since tracking began</span>' : shortDay(l.last_change) + ' ' + upDown(l.change_pct)},
          {key: 'vs_public_pct', label: 'Against public price', num: true, render: (l) => upDown(l.vs_public_pct)},
        ], grp.lines, {sort: 'price'}));
      });
    },
    async flows(box) {
      const rows = await get('signals/flows.json');
      box.innerHTML = '<p class="lede">Money moving into or out of the funds, worked out from each fund\'s change in shares outstanding times its price. ' +
        'Research reads this as a mood gauge, and a contrary one: themes with record inflows have tended to do worse afterwards. ' +
        '"Hot" and "cold" mark a 5-day total far outside the theme\'s own history, once 30 days are saved. ' +
        '"Picker moves" is how many more buys than sells the Pickers in that theme made over 20 days, so you can see when the crowd and the managers disagree.</p>' +
        '<h2>By theme</h2><div id="t"></div><h2>By bucket</h2><div id="b"></div><h2>Daily money in and out</h2><div class="controls"><select id="pick" aria-label="Theme"></select></div><div id="c"></div>';
      const cols = (kind) => [
        {key: 'name', label: kind === 'theme' ? 'Theme' : 'Bucket', render: (r) => kind === 'theme' ? esc(r.name) : bucket(r.name)},
        {key: 'funds', label: 'Funds', num: true, cls: 'hide-sm'},
        {key: 'assets', label: 'Size', num: true, cls: 'hide-sm', render: (r) => money(r.assets)},
        {key: 'flow_5d', label: 'Last 5 days', num: true, render: (r) => '<span class="' + (r.flow_5d > 0 ? 'up' : r.flow_5d < 0 ? 'down' : '') + '">' + money(r.flow_5d) + '</span><span class="sub">' + signed(r.flow_5d_pct, 2) + '</span>'},
        {key: 'flow_20d', label: 'Last 20 days', num: true, render: (r) => '<span class="' + (r.flow_20d > 0 ? 'up' : r.flow_20d < 0 ? 'down' : '') + '">' + money(r.flow_20d) + '</span><span class="sub">' + signed(r.flow_20d_pct, 2) + '</span>'},
      ].concat(kind === 'theme' ? [{key: 'picker_net_20d', label: 'Picker moves', num: true, render: (r) => r.picker_net_20d == null ? '' : (r.picker_net_20d > 0 ? '+' : '') + r.picker_net_20d}] : [])
        .concat([{key: 'heat', label: '', noSort: true, render: (r) => r.heat ? '<span class="lvl ' + (r.heat === 'hot' ? 'alert' : 'watch') + '">' + (r.heat === 'hot' ? 'Hot' : 'Cold') + '</span>' : ''}]);
      mount('#t', table(cols('theme'), rows.filter((r) => r.kind === 'theme'), {sort: 'flow_20d'}));
      mount('#b', table(cols('bucket'), rows.filter((r) => r.kind === 'bucket'), {sort: 'flow_20d'}));
      const sel = box.querySelector('#pick');
      sel.innerHTML = rows.map((r, i) => '<option value="' + i + '">' + esc(r.kind === 'bucket' ? r.name + ' (bucket)' : r.name) + '</option>').join('');
      const go = () => {
        const r = rows[+sel.value];
        let run = 0;
        lineChart(box.querySelector('#c'), [{name: r.name + ', money in since ' + shortDay(r.daily[0][0]), short: r.name, color: FUND_COLORS[0],
          points: r.daily.map(([d, v]) => [d, (run += v)])}], {fmt: money, zero: true, label: 'Money in and out of ' + r.name,
          empty: 'Money flows need two days of shares outstanding.'});
      };
      sel.onchange = go; go();
    },
    async launches(box) {
      const l = await get('signals/launches.json');
      box.innerHTML = '<p class="lede">Fund companies launch new funds when a theme is already popular, so a wave of launches has tended to come near a peak. ' +
        'Funds launched into hot themes lost about 30% against the market over their first five years in one study. A wave of closings has marked the bottom. ' +
        'This checks the full list of US-listed ETFs every day for theme funds that appear or disappear, including leveraged and single-stock funds, a common sign of froth.</p>' +
        (l.checked ? '<p class="note">Last checked ' + day(l.checked) + '.</p>' : '<p class="notice">The first check runs with the next daily collection. It only records what exists; new listings and closings count from then on.</p>') +
        '<h2>By theme</h2><div id="a"></div><h2>Latest listings and closings</h2><div id="b"></div>';
      if (l.by_theme.length) mount('#a', table([
        {key: 'theme', label: 'Theme'},
        {key: 'new_90d', label: 'New, 90 days', num: true}, {key: 'new_365d', label: 'New, 1 year', num: true},
        {key: 'closed_90d', label: 'Closed, 90 days', num: true}, {key: 'closed_365d', label: 'Closed, 1 year', num: true},
      ], l.by_theme, {sort: 'new_90d'})); else box.querySelector('#a').innerHTML = '<p class="empty">No listings or closings counted yet.</p>';
      if (l.rows.length) mount('#b', table([
        {key: 'date', label: 'Noticed', render: (r) => day(r.date)},
        {key: 'symbol', label: 'Fund', render: (r) => '<span class="tk">' + esc(r.symbol) + '</span><span class="sub">' + esc(r.name) + '</span>'},
        {key: 'theme', label: 'Theme'},
        {key: 'event', label: '', render: (r) => r.event === 'listed' ? '<span class="up">Listed</span>' : '<span class="down">Closed</span>'},
      ], l.rows, {sort: 'date', page: 50})); else box.querySelector('#b').innerHTML = '<p class="empty">Nothing yet.</p>';
    },
    async newbuys(box) {
      const n = await get('signals/newbuys.json');
      box.innerHTML = '<p class="lede">Every time a company buys a stock it didn\'t hold anywhere before, the price that day is saved. ' +
        'This tracks how each company\'s new buys do afterwards against SPY, at 20, 60 and 120 collection days. Research finds the return on a fund\'s new holdings predicts how the fund does. ' +
        'Hit rates show once a company has ' + n.min + ' finished buys; until then the sample is too small to mean much.</p><h2>Scorecard</h2><div id="a"></div><h2>Latest new buys</h2><div id="b"></div>';
      const hz = (h) => ({key: 'avg_excess_' + h, label: h + ' days', num: true, render: (s) => s['n_' + h] ? upDown(s['avg_excess_' + h]) + '<span class="sub">' + (s['hit_' + h] != null ? s['hit_' + h] + '% beat SPY, ' : '') + plural(s['n_' + h], 'buy') + '</span>' : ''});
      mount('#a', table([
        {key: 'company', label: 'Company', render: (s) => bucketMark(s.bucket, s.company)},
        {key: 'new_buys', label: 'New buys', num: true},
        {key: 'avg_excess_now', label: 'Against SPY so far', num: true, render: (s) => upDown(s.avg_excess_now)},
      ].concat(n.horizons.map(hz)), n.score, {sort: 'new_buys'}));
      if (n.rows.length) mount('#b', table([
        {key: 'date', label: 'Bought', render: (r) => day(r.date)},
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'company', label: 'Company', render: (r) => esc(r.company)},
        {key: 'entry_price', label: 'Price then', num: true, render: (r) => price(r.entry_price)},
        {key: 'ret_now', label: 'Since', num: true, render: (r) => upDown(r.ret_now)},
        {key: 'excess_now', label: 'Against SPY', num: true, render: (r) => upDown(r.excess_now)},
      ], n.rows, {sort: 'date', page: 50})); else box.querySelector('#b').innerHTML = '<p class="empty">No new buys since tracking began.</p>';
    },
    async crowding(box) {
      const c = await get('signals/crowding.json');
      box.innerHTML = '<p class="lede">When many funds own a big slice of a company, a wave of selling has fewer buyers to absorb it. ' +
        'The first list is the share of each US company that these funds own together, using share counts companies report to the SEC. These ' + '158 funds are only part of all owners, so use it to compare stocks, not as a total. ' +
        'Trading volume is not available from a source that allows automated access, so "days to sell" can\'t be shown yet.</p>' +
        '<h2>Biggest share owned by these funds</h2><div id="a"></div><h2>Held mostly by funds losing money</h2><p class="note">Share of the tracked dollars in each stock that sit in funds whose shares outstanding fell 5% or more over their last 5 files. If those funds keep shrinking they sell these stocks.</p><div id="b"></div>';
      if (c.rows.length) mount('#a', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'owned_pct', label: 'Owned by these funds', num: true, render: (r) => pct(r.owned_pct, 2)},
        {key: 'companies', label: 'Companies', num: true},
        {key: 'sec_as_of', label: 'SEC count as of', cls: 'hide-sm', render: (r) => day(r.sec_as_of)},
      ], c.rows, {sort: 'owned_pct', page: 50})); else box.querySelector('#a').innerHTML = '<p class="empty">The SEC share counts load with the next daily run.</p>';
      if (c.outflow.length) mount('#b', table([
        {key: 'name', label: 'Stock', render: stockCell},
        {key: 'outflow_share', label: 'In shrinking funds', num: true, render: (r) => pct(r.outflow_share, 0)},
        {key: 'companies', label: 'Companies', num: true},
      ], c.outflow, {sort: 'outflow_share', page: 50})); else box.querySelector('#b').innerHTML = '<p class="empty">No stock is held mostly by shrinking funds.</p>';
    },
    async styles(box, summary) {
      const st = await get('signals/styles.json');
      box.innerHTML = '<p class="lede">How each fund invests. <strong>Active share</strong> is how much of the fund differs from the index funds\' combined holdings: 0% is a copy, 100% shares nothing. ' +
        'A Picker below about 60% behaves much like an index fund. <strong>Top 10</strong> is the weight in its ten biggest holdings. <strong>Turnover</strong> is the stocks added and dropped over 20 days as a share of its holdings. ' +
        '<strong>Days held</strong> is the typical time between buying and selling a stock, once the fund has done both during tracking.</p>' +
        '<div class="controls"><select id="b" aria-label="Bucket"><option value="">All buckets</option>' + summary.buckets.map((b) => '<option>' + b + '</option>').join('') + '</select></div><div id="a"></div>' +
        '<h2>Where the money is, by country</h2><p class="note">Share of each bucket\'s dollars by the country where each stock trades, from the latest files.</p><div id="g"></div>';
      const sel = box.querySelector('#b');
      const go = () => {
        const rows = st.funds.filter((f) => !sel.value || f.bucket === sel.value);
        mount('#a', table([
          {key: 'fund', label: 'Fund', render: (f) => '<a class="tk" href="' + fundHref(f.fund) + '">' + esc(f.fund) + '</a><span class="sub">' + esc(f.company) + ', ' + esc(f.theme) + '</span>'},
          {key: 'bucket', label: 'Bucket', cls: 'hide-sm', render: (f) => bucket(f.bucket)},
          {key: 'active_share', label: 'Active share', num: true, render: (f) => f.active_share == null ? '' : (f.bucket === 'Picker' && f.active_share < 60 ? '<span class="down" title="Looks like an index fund">' + pct(f.active_share, 0) + '</span>' : pct(f.active_share, 0))},
          {key: 'top10_pct', label: 'Top 10', num: true, render: (f) => pct(f.top10_pct, 0)},
          {key: 'holdings', label: 'Holdings', num: true, cls: 'hide-sm'},
          {key: 'turnover_20d_pct', label: 'Turnover', num: true, render: (f) => pct(f.turnover_20d_pct, 0)},
          {key: 'median_days_held', label: 'Days held', num: true, cls: 'hide-sm'},
        ], rows, {sort: 'active_share'}));
      };
      sel.onchange = go; go();
      const countries = [...new Set(summary.buckets.flatMap((b) => (st.countries[b] || []).map((c) => c.country)))];
      const lastOf = (b, c) => { const x = (st.countries[b] || []).find((y) => y.country === c); return x ? x.points[x.points.length - 1][1] : null; };
      mount('#g', table([{key: 'c', label: 'Country'}].concat(summary.buckets.map((b) => ({key: b, label: b, num: true, render: (r) => r[b] == null ? '' : pct(r[b], 1)}))),
        countries.map((c) => Object.assign({c}, Object.fromEntries(summary.buckets.map((b) => [b, lastOf(b, c)])))), {sort: 'Scout'}));
    },
  };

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
      '<h2>Signals</h2><p>The <a href="#/signals">Signals page</a> reads the same files ten more ways: who got to a stock first, shared big bets, herding, exits, private company prices, money flows by theme, new theme fund launches, a scorecard for each company\'s new buys, crowding, and fund styles. ' +
      'Each one comes from published research on fund holdings, worked out with plain arithmetic. Changes also take out money moving in and out of a fund using its own share count, once a company\'s timing has been seen on enough days.</p>' +
      '<h2>Same company, different listings</h2><p>Some companies trade in more than one place: TSMC in New York (TSM) and Taiwan (2330), Alibaba in New York and Hong Kong, many Chinese companies in Hong Kong and Shanghai or Shenzhen. These are counted as one company. The list is kept by hand in the project.</p>' +
      '<h2>Estimated numbers</h2><p>Numbers with a dotted underline are worked out, not reported. State Street\'s files have no dollar value per holding, so it is the holding\'s weight times the fund\'s size. A few funds don\'t report their total size, so it is shares out times price per share, or the holdings added up. Holdings shown at $0 are ones the fund itself values at zero, such as Russian stocks since the 2022 sanctions.</p>' +
      '<h2>Where the data comes from</h2><p>Each fund company\'s own public holdings files. For WisdomTree, Global X, Invesco and Neuberger Berman, whose sites turn away automated downloads, the files are read in an ordinary web browser. Fund names come from the Nasdaq symbol directory. Stock codes are matched with OpenFIGI, a free public lookup.</p>' +
      '<p class="note">Research data, not investment advice. Everything is in the <a href="https://github.com/kalebwolfgang/ai-fund-tracker">project on GitHub</a>.</p></div>');
  }

  /* ---------- router ---------- */
  async function route() {
    const parts = location.hash.split('?')[0].replace(/^#\/?/, '').split('/');
    const name = parts[0] || 'overlap', arg = decodeURIComponent(parts.slice(1).join('/'));
    const nav = {overlap: 'overlap', changes: 'changes', signals: 'signals', stocks: 'stocks', stock: 'stocks', funds: 'funds', fund: 'funds', compare: 'compare', about: 'about'}[name] || 'overlap';
    document.querySelectorAll('nav a').forEach((a) => { if (a.dataset.nav === nav) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    try {
      if (name === 'changes') await changes();
      else if (name === 'stocks') await stocks();
      else if (name === 'stock') await stock(arg);
      else if (name === 'funds') await funds();
      else if (name === 'fund') await fund(arg);
      else if (name === 'about') await about();
      else if (name === 'compare') await compare();
      else if (name === 'signals') await signals();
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
