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
  const BUCKET_HELP = {Scout: 'Scout: niche theme specialists, usually first to a new idea', Picker: 'Picker: managers choosing stocks by judgment',
    Hybrid: 'Hybrid: a mix of picked and rules-based funds', Confirmer: 'Confirmer: big index funds; when they buy, a theme has gone mainstream'};
  const bucket = (b) => '<span class="bk b-' + esc(b) + '" title="' + esc(BUCKET_HELP[b] || b) + '">' + esc(b) + '</span>';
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


  /* ---------- Home: every stock move, each stock once ----------
     moves.json: [date, fund, kind (0 new buy, 1 added more, 2 sold out, 3 cut back), stock, weight].
     Each list counts the funds that made that move on the stock in the chosen window. */
  async function home() {
    const [summary, mv] = await Promise.all([get('summary.json'), get('moves.json')]);
    const all = summary.dates.filter((d) => d <= summary.latest_date);
    const pr = params();
    let span = {'1': 1, '5': 5, '22': 22}[pr.get('w')] || 1, area = pr.get('area') || '';
    const KINDS = [['New buys', 'Stocks a fund did not own before.', 'up'], ['Added more', 'Stocks a fund bought more of.', 'up'],
      ['Sold out', 'Stocks a fund dropped completely.', 'down'], ['Cut back', 'Stocks a fund sold part of.', 'down']];
    page('<h1>What the funds are buying and selling</h1>' +
      '<p class="lede">Each stock shows once, with the number of funds that made that move. Click a stock to see which funds. ' +
      'Funds that track an index (grey tag) move on a schedule, not by choice.</p>' +
      '<div class="controls"><div class="periods" role="group" aria-label="Time span" id="span"></div><span class="note" id="span-note"></span></div>' +
      '<div id="area-chip"></div><div class="cards" id="lists"></div>' +
      '<section class="card wide"><h2>Areas growing and shrinking</h2><p class="note">Each area counts the funds\' buys (new buys and added more) against their sells ' +
      '(sold out and cut back) for its stocks. Click an area to see only its stocks above.</p><div id="areas"></div></section>');
    const spanBox = main.querySelector('#span');
    [[1, '1 day'], [5, '5 days'], [22, '1 month']].forEach(([n, label]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', n === span);
      b.onclick = () => { span = n; spanBox.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); };
      spanBox.appendChild(b);
    });
    const fundTag = (f) => { const i = mv.funds[f] || ['', '']; return '<a href="' + fundHref(f) + '">' + esc(f) + '</a> ' + bucketMark(i[1], '') + '<span class="muted">' + esc(i[0]) + '</span>'; };
    function draw() {
      setParams({w: span === 1 ? '' : span, area});
      const days = all.slice(-span), from = days[0], to = days[days.length - 1];
      main.querySelector('#span-note').textContent = (days.length === 1 ? day(to) : shortDay(from) + ' to ' + day(to)) +
        (days.length < span ? ' (all the data so far)' : '');
      const inWin = mv.moves.filter((m) => m[0] >= from && m[0] <= to);
      // per kind: stock -> {fund -> [dates, weight]}
      const by = [{}, {}, {}, {}], areaCount = {};
      inWin.forEach(([d, f, k, s, w]) => {
        const st = mv.stocks[s] || ['', '', 0], a = mv.areas[st[2]];
        const ac = areaCount[a] = areaCount[a] || {buy: new Set(), sell: new Set()};
        (k < 2 ? ac.buy : ac.sell).add(f + '|' + s);
        if (area && a !== area) return;
        const e = by[k][s] = by[k][s] || {};
        const r = e[f] = e[f] || {dates: [], w: null};
        r.dates.push(d); if (w != null) r.w = w;
      });
      main.querySelector('#area-chip').innerHTML = area ? '<p class="area-chip">Showing only <b>' + esc(area) + '</b> <button type="button" class="chip" id="clear-area">Show all areas</button></p>' : '';
      const clr = main.querySelector('#clear-area'); if (clr) clr.onclick = () => { area = ''; draw(); };
      const lists = main.querySelector('#lists'); lists.innerHTML = '';
      KINDS.forEach(([title, help, cls], k) => {
        const rows = Object.entries(by[k]).map(([s, fs]) => {
          const funds = Object.keys(fs), comps = new Set(funds.map((f) => (mv.funds[f] || [''])[0]));
          return {s, fs, n: funds.length, c: comps.size, w: Math.max(0, ...funds.map((f) => fs[f].w || 0))};
        }).sort((a, b) => b.n - a.n || b.c - a.c || b.w - a.w);
        const sec = document.createElement('section'); sec.className = 'card';
        sec.innerHTML = '<h2><span class="' + cls + '">' + title + '</span> <span class="count">' + rows.length + '</span></h2><p class="note">' + help + '</p><div class="mlist"></div>';
        lists.appendChild(sec);
        const box = sec.querySelector('.mlist');
        let shown = 12;
        const render = () => {
          box.innerHTML = rows.length ? '<ul class="plain moves-list">' + rows.slice(0, shown).map((r) => {
            const st = mv.stocks[r.s] || ['', '', 0];
            const detail = Object.entries(r.fs).sort((a, b) => (b[1].w || 0) - (a[1].w || 0)).map(([f, x]) =>
              '<li>' + fundTag(f) + '<span class="right">' + (span > 1 ? '<span class="muted">' + x.dates.map(shortDay).join(', ') + '</span>' : '') +
              (x.w != null ? pct(x.w, 1) : '') + '</span></li>').join('');
            return '<li><details><summary><a href="' + stockHref(r.s) + '"><span class="tk">' + esc(tk(st[0]) || st[1].slice(0, 24)) + '</span></a>' +
              '<span class="muted">' + esc(st[1]) + '</span><span class="right"><b class="' + cls + '">' + r.n + '</b> ' + (r.n === 1 ? 'fund' : 'funds') +
              (r.n > 1 ? '<span class="muted small">' + plural(r.c, 'company', 'companies') + '</span>' : '') + '</span></summary>' +
              '<p class="area-tag">' + esc(mv.areas[st[2]]) + '</p><ul class="plain sub-list">' + detail + '</ul></details></li>';
          }).join('') + '</ul>' + (rows.length > shown ? '<button class="more" type="button">Show all ' + rows.length + '</button>' : '') :
            '<p class="empty-sm">None' + (area ? ' in this area' : '') + ' for this time span.</p>';
          const more = box.querySelector('button.more'); if (more) more.onclick = () => { shown = rows.length; render(); };
        };
        render();
      });
      // areas: growing at the top, shrinking at the bottom
      const ar = Object.entries(areaCount).map(([a, c]) => ({a, b: c.buy.size, s: c.sell.size, net: c.buy.size - c.sell.size}))
        .sort((x, y) => y.net - x.net || y.b - x.b);
      const mx = Math.max(1, ...ar.map((r) => Math.max(r.b, r.s)));
      main.querySelector('#areas').innerHTML = ar.length ? '<ul class="plain area-bars">' + ar.map((r) =>
        '<li class="' + (r.a === area ? 'on' : '') + '"><button type="button" class="area-name" data-a="' + esc(r.a) + '">' + esc(r.a) + '</button>' +
        '<span class="two"><span class="half l"><i class="neg" style="width:' + (r.s / mx * 100).toFixed(0) + '%"></i></span><span class="half r"><i class="pos" style="width:' + (r.b / mx * 100).toFixed(0) + '%"></i></span></span>' +
        '<span class="right"><span class="down">' + r.s + ' sells</span><span class="up">' + r.b + ' buys</span><b class="' + (r.net > 0 ? 'up' : r.net < 0 ? 'down' : '') + '">' +
        (r.net > 0 ? 'Growing' : r.net < 0 ? 'Shrinking' : 'Even') + '</b></span></li>').join('') + '</ul>' :
        '<p class="empty-sm">No moves in this time span.</p>';
      main.querySelectorAll('.area-name').forEach((b) => { b.onclick = () => { area = area === b.dataset.a ? '' : b.dataset.a; draw(); window.scrollTo({top: 0, behavior: 'smooth'}); }; });
    }
    draw();
  }

  /* ---------- Overview (the old home page) ---------- */
  async function today() {
    const [summary, alerts, ch, fundsAll] = await Promise.all([get('summary.json'), get('alerts.json'), get('changes.json'), get('funds.json')]);
    const d = summary.latest_date;
    const info = Object.fromEntries(fundsAll.map((f) => [f.fund, f]));
    const dayCh = ch.filter((c) => c.date === d);
    const count = (k) => dayCh.reduce((a, c) => a + c[k].length, 0);
    const changed = dayCh.filter((c) => c.added.length + c.sold.length + c.raised.length + c.cut.length).length;
    const buys = alerts.filter((a) => a.side === 'in'), sells = alerts.filter((a) => a.side === 'out');
    // Signal board: each fund company's buys and sells on the latest day.
    const byComp = {};
    dayCh.forEach((c) => {
      const co = (info[c.fund] || {}).company; if (!co) return;
      const b = byComp[co] = byComp[co] || {buy: 0, sell: 0};
      b.buy += c.added.length + c.raised.length; b.sell += c.sold.length + c.cut.length;
    });
    const board = '<div class="board" role="img" aria-label="Buys and sells by each fund company"><div class="board-head"><span>The ' + summary.companies.length + ' fund companies, ' + esc(shortDay(d)) + '</span><span>buys / sells</span></div><div class="board-grid">' +
      summary.companies.map((co) => {
        const b = byComp[co] || {buy: 0, sell: 0}, net = b.buy - b.sell;
        return '<div class="board-cell ' + (net > 0 ? 'hot' : net < 0 ? 'cold' : '') + '" style="--c:var(--' + summary.company_bucket[co].toLowerCase() + ')" title="' + esc(co + ': ' + b.buy + ' buys, ' + b.sell + ' sells') + '">' +
          '<b>' + esc(({'Franklin Templeton': 'Franklin', 'Neuberger Berman': 'Neuberger', 'Janus Henderson': 'Janus', 'Goldman Sachs': 'Goldman', 'T. Rowe Price': 'T. Rowe',
            'KraneShares': 'Krane', 'WisdomTree': 'Wisdom Tree', 'First Trust': 'First Trust', 'State Street': 'State Street', 'Capital Group': 'Capital', 'Cohen & Steers': 'Cohen & S.', 'Federated Hermes': 'Federated', 'Guinness Atkinson': 'Guinness', 'American Beacon': 'Am. Beacon', 'Hotchkis & Wiley': 'Hotchkis', 'Sound Income': 'Sound'})[co] || co) + '</b>' +
          '<span>' + (b.buy || b.sell ? '<span class="bu">' + b.buy + '</span> / <span class="se">' + b.sell + '</span>' : '<span class="quiet">quiet</span>') + '</span></div>';
      }).join('') + '</div><div class="board-foot">' + summary.buckets.map(bucket).join('') + '</div></div>';
    page('<div class="hero"><div><h1>What the funds did ' + (d ? 'on ' + day(d) : 'lately') + '</h1>' +
      '<p class="lede">Every day this site reads the full holdings of ' + summary.funds + ' funds at ' + summary.companies.length +
      ' companies, from AI specialists to banks and real estate, and looks for the moment several companies move into the same idea. <a href="#/about">How it works</a></p></div>' + board + '</div>' +
      '<ul class="facts big">' +
      '<li><span class="v">' + changed + '</span><span class="k">funds made changes</span></li>' +
      '<li><span class="v">' + count('added') + '</span><span class="k">new stocks bought</span></li>' +
      '<li><span class="v">' + count('sold') + '</span><span class="k">stocks sold out</span></li>' +
      '<li><span class="v">' + buys.filter((a) => a.level === 'alert').length + '</span><span class="k">alerts (5+ companies buying)</span></li>' +
      '</ul>' +
      '<div class="cards">' +
      '<section class="card wide"><h2>Moving together</h2><p class="note">Stocks ' + summary.rules.watch_at + ' or more companies bought lately.</p><div id="t-move"></div><p class="more-link"><a href="#/overlap">All overlap</a></p></section>' +
      '<section class="card"><h2>Biggest new buys</h2><p class="note">Stocks a fund didn\'t own the day before, by size in the fund.</p><div id="t-new"></div><p class="more-link"><a href="#/changes">All changes</a></p></section>' +
      '<section class="card"><h2>Not in index funds yet</h2><p class="note">Held by the most Scout and Picker companies, by no index fund.</p><div id="t-first"></div><p class="more-link"><a href="#/signals?tab=first">Who got there first</a></p></section>' +
      '<section class="card"><h2>Where money is going</h2><p class="note">Money in and out of each theme\'s funds, last 5 days.</p><div id="t-flow"></div><p class="more-link"><a href="#/maps?view=heat">Theme heat map</a></p></section>' +
      '<section class="card"><h2>Private company prices</h2><p class="note">Latest changes in what funds say a private share is worth.</p><div id="t-marks"></div><p class="more-link"><a href="#/signals?tab=marks">All private prices</a></p></section>' +
      '</div>' +
      '<h2>Explore</h2><div class="explore">' +
      [['#/signals', 'Signals', 'Ten ways to read the data: herding, big bets, exits, crowding and more'],
        ['#/maps', 'Maps', 'The data as pictures: money map, heat map, company look-alikes, stock network'],
        ['#/stocks', 'Stocks', 'Every stock the funds hold, and who holds it'],
        ['#/funds', 'Funds', 'All ' + summary.funds + ' funds, with their holdings and history'],
        ['#/compare', 'Compare', 'Funds against SPY and QQQ on one chart']].map(([h, t, x]) => '<a class="tile" href="' + h + '"><b>' + t + '</b><span>' + x + '</span></a>').join('') +
      '</div>');
    // moving together
    const mv = buys.slice(0, 6);
    main.querySelector('#t-move').innerHTML = mv.length ? '<ul class="plain">' + mv.map((a) => '<li><a href="' + stockHref(a.id) + '"><span class="tk">' + esc(tk(a.ticker)) + '</span></a> <span class="muted">' + esc(a.name) + '</span>' +
      '<span class="right">' + strip(summary, a.companies, a.held_by, 'in') + ' <b>' + a.count + '</b></span></li>').join('') + '</ul>' :
      '<p class="empty-sm">No stock has ' + summary.rules.watch_at + ' or more companies buying it right now. That is normal on most days; this is the signal to wait for.</p>';
    // new buys
    const adds = dayCh.flatMap((c) => c.added.map((it) => Object.assign({fund: c.fund}, it))).sort((a, b) => (b.weight || 0) - (a.weight || 0)).slice(0, 7);
    main.querySelector('#t-new').innerHTML = adds.length ? '<ul class="plain">' + adds.map((a) => '<li><a href="' + stockHref(a.id) + '"><span class="tk">' + esc(tkOrName(a)) + '</span></a> <span class="muted">in <a href="' + fundHref(a.fund) + '">' + esc(a.fund) + '</a>, ' + esc(info[a.fund] ? info[a.fund].company : '') + '</span><span class="right">' + pct(a.weight, 1) + '</span></li>').join('') + '</ul>' :
      '<p class="empty-sm">No new buys on this day.</p>';
    try {
      const [diff, flows, marks] = await Promise.all([get('signals/diffusion.json'), get('signals/flows.json'), get('signals/marks.json')]);
      const ny = diff.filter((r) => r.status === 'not_confirmed').slice(0, 6);
      main.querySelector('#t-first').innerHTML = ny.length ? '<ul class="plain">' + ny.map((r) => '<li><a href="' + stockHref(r.id) + '"><span class="tk">' + esc(tk(r.ticker)) + '</span></a> <span class="muted">' + esc(r.name) + '</span><span class="right">' + r.lead + ' companies</span></li>').join('') + '</ul>' : '<p class="empty-sm">None right now.</p>';
      const th = flows.filter((r) => r.kind === 'theme' && r.flow_5d).sort((a, b) => b.flow_5d - a.flow_5d);
      const pickF = th.length > 6 ? th.slice(0, 3).concat(th.slice(-3)) : th;
      const mx = Math.max(1, ...pickF.map((r) => Math.abs(r.flow_5d)));
      main.querySelector('#t-flow').innerHTML = pickF.length ? '<ul class="plain bars">' + pickF.map((r) => '<li><span class="bl">' + esc(r.name) + '</span><span class="bar"><i class="' + (r.flow_5d >= 0 ? 'pos' : 'neg') + '" style="width:' + Math.max(2, Math.abs(r.flow_5d) / mx * 100).toFixed(0) + '%"></i></span><span class="right ' + (r.flow_5d >= 0 ? 'up' : 'down') + '">' + money(r.flow_5d) + '</span></li>').join('') + '</ul>' : '<p class="empty-sm">Money flows need two days of data.</p>';
      const seenM = new Set(), mf = marks.feed.filter((r) => { const k = r.id + r.company; if (seenM.has(k)) return false; seenM.add(k); return true; }).slice(0, 5);
      main.querySelector('#t-marks').innerHTML = mf.length ? '<ul class="plain">' + mf.map((r) => '<li><a href="' + stockHref(r.id) + '">' + esc(r.name) + '</a> <span class="muted">' + esc(r.company) + ', ' + shortDay(r.date) + '</span><span class="right">' + upDown(r.change_pct) + '</span></li>').join('') + '</ul>' : '<p class="empty-sm">No fund has changed a private price since tracking began. Funds often update these only monthly.</p>';
    } catch (e) { /* signals not built yet */ }
  }

  /* ---------- header search: stocks and funds ---------- */
  function setupSearch() {
    const input = document.getElementById('gsearch'), list = document.getElementById('gresults');
    if (!input) return;
    let data = null, hits = [], cur = -1;
    const load = async () => {
      if (data) return data;
      const [st, fu] = await Promise.all([get('stocks.json'), get('funds.json')]);
      data = fu.map((f) => ({kind: 'Fund', label: f.fund, sub: f.name || f.company, href: fundHref(f.fund), key: (f.fund + ' ' + (f.name || '') + ' ' + f.company).toLowerCase(), rank: 0}))
        .concat(st.map((s) => ({kind: 'Stock', label: tk(s.ticker) || s.name.slice(0, 18), sub: s.name, href: stockHref(s.id), key: ((s.ticker || '') + ' ' + s.name).toLowerCase(), t: (tk(s.ticker) || '').toLowerCase(), rank: s.companies})));
      return data;
    };
    const close = () => { list.hidden = true; cur = -1; input.setAttribute('aria-expanded', 'false'); };
    const show = () => {
      list.innerHTML = hits.map((h, i) => '<a role="option" href="' + h.href + '" class="' + (i === cur ? 'on' : '') + '"><span class="kind">' + h.kind + '</span><b>' + esc(h.label) + '</b><span class="muted">' + esc(h.sub) + '</span></a>').join('') ||
        '<p class="muted pad">Nothing matches.</p>';
      list.hidden = false; input.setAttribute('aria-expanded', 'true');
    };
    input.addEventListener('focus', load);
    input.addEventListener('input', async () => {
      const q = input.value.trim().toLowerCase();
      if (!q) { close(); return; }
      const all = await load();
      hits = all.filter((h) => h.key.includes(q)).sort((a, b) => ((b.label.toLowerCase() === q || b.t === q) - (a.label.toLowerCase() === q || a.t === q)) ||
        ((b.label.toLowerCase().startsWith(q)) - (a.label.toLowerCase().startsWith(q))) || (b.rank - a.rank)).slice(0, 8);
      cur = hits.length ? 0 : -1; show();
    });
    input.addEventListener('keydown', (e) => {
      if (list.hidden) return;
      if (e.key === 'ArrowDown') { cur = Math.min(hits.length - 1, cur + 1); show(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { cur = Math.max(0, cur - 1); show(); e.preventDefault(); }
      else if (e.key === 'Enter' && hits[cur]) { location.hash = hits[cur].href; input.value = ''; close(); input.blur(); e.preventDefault(); }
      else if (e.key === 'Escape') close();
    });
    list.addEventListener('click', () => { input.value = ''; close(); });
    document.addEventListener('click', (e) => { if (!e.target.closest('.gsearch')) close(); });
  }
  /* In-page section links for long pages. */
  function fundSummary(f, n) {
    const sty = f.style || {};
    let t = 'Run by ' + f.company + ' (a ' + f.bucket + ' company)' + (f.theme ? ', theme: ' + f.theme : '') + '. It holds ' + n + ' stocks';
    t += sty.top10_pct != null ? ', with ' + Math.round(sty.top10_pct) + '% in its top 10.' : '.';
    if (sty.active_share != null) t += ' About ' + Math.round(sty.active_share) + '% of it differs from what the index funds hold.';
    if (f.flow_5d_pct != null && Math.abs(f.flow_5d_pct) >= 0.5) t += ' Money has been ' + (f.flow_5d_pct > 0 ? 'coming in' : 'going out') + ' lately (' + signed(f.flow_5d_pct, 1) + ' shares over its last 5 files).';
    return esc(t);
  }
  function stockSummary(s, summary) {
    const by = {}; s.holders.forEach((h) => { (by[h.bucket] = by[h.bucket] || new Set()).add(h.company); });
    const mix = summary.buckets.filter((b) => by[b]).map((b) => plural(by[b].size, b.toLowerCase())).join(', ');
    let t = 'Held by ' + s.companies + ' of the ' + summary.companies.length + ' fund companies (' + mix + ').';
    if (s.moved_in.length) t += ' ' + plural(s.moved_in.length, 'company', 'companies') + ' bought it in the last ' + summary.rules.window + ' collection days.';
    if (s.moved_out.length) t += ' ' + plural(s.moved_out.length, 'company', 'companies') + ' sold.';
    if (!by.Confirmer) t += ' No index fund holds it yet.';
    return esc(t);
  }
  function jumpLinks(items) {
    return '<nav class="jump" aria-label="On this page">' + items.map(([id, label]) => '<a href="javascript:void 0" data-jump="' + id + '">' + esc(label) + '</a>').join('') + '</nav>';
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-jump]');
    if (!a) return;
    const el = document.getElementById(a.dataset.jump + '-h') || document.getElementById(a.dataset.jump);
    if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'});
  });

  /* ---------- Overlap ---------- */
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
          (x.resize_pct != null && !x.broad_change_pct ? '<span class="sub" title="Almost every holding moved by the same amount on one day, usually money coming in or going out">whole fund ' + signed(x.resize_pct) + '</span>' : '') +
          ((x.held_back || []).length ? '<span class="sub" title="These stayed put while the rest of the fund moved, often locked-up or private shares. Not counted as trades.">didn\'t move with the fund: ' + x.held_back.map((s) => esc(tkOrName(s))).join(', ') + '</span>' : '') +
          (x.rebalance ? '<span class="sub" title="A quarter or more of the holdings changed: usually a scheduled rebalance">rebalance</span>' : '') +
          (x.review_window ? '<span class="sub" title="' + esc(x.review_window) + '">index review week</span>' : '') +
          ((x.deals || []).length ? '<span class="sub" title="Shares handed over because a company this fund owned was bought with stock. Not a purchase.">from a merger: ' + x.deals.map((s) => esc(tkOrName(s))).join(', ') + '</span>' : '') +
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
  const inHand = (iso) => { const t = new Date(iso); return isNaN(t) ? '' : t.toLocaleString('en-US', {month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', timeZone: 'America/New_York'}) + ' ET'; };
  /* ---------- Paper trades: signals logged each day and scored later (no real money) ---------- */
  async function paperPage() {
    const p = await get('paper.json');
    const pr = params();
    let h = pr.get('h') || '5', sig = pr.get('sig') || '';
    if (!p.horizons.map(String).includes(h)) h = '5';
    page('<h1>Paper trades</h1><p class="lede">Each signal is scored like a pretend buy at the first market close after its data was actually in hand, since some funds post a day or more late. No hindsight. ' +
      'A buy signal wins when the stock beats QQQ; a sell signal wins when it does worse. No real money, no AI. ' +
      'Data since ' + day(p.first_date) + ', so scores fill in as the days add up.' +
      (p.set_aside ? ' ' + plural(p.set_aside, 'early row') + ' came from index funds counted as managers by mistake; they stay in the log file but are not scored.' : '') +
      (p.repeats ? ' ' + plural(p.repeats, 'repeat') + ' of a signal already logged ' + (p.repeats === 1 ? 'is' : 'are') + ' not counted again.' : '') + '</p>' +
      '<div class="controls"><div class="periods" role="group" aria-label="Check after" id="p-h"></div><span class="note">collection days after the pretend buy</span></div>' +
      '<h2>How each signal is doing</h2><div id="p-sigs"></div>' +
      '<h2>Best managers so far</h2><p class="note">Every new buy by each fund company\'s managers (index funds left out), scored the same way.</p><div id="p-co"></div>' +
      '<h2>How late each company\'s files arrive</h2><p class="note">Trading days from a file\'s date until it could be traded on (1 means the next day\'s close).</p><div id="p-lag"></div>' +
      '<h2>Signal log</h2><div class="controls"><select id="p-sig" aria-label="Signal"><option value="">All signals</option>' +
      p.signals.filter((s) => s.key !== 'new_buy').map((s) => '<option value="' + s.key + '">' + esc(s.name) + '</option>').join('') + '</select></div><div id="p-log"></div>');
    const hBox = main.querySelector('#p-h'), sel = main.querySelector('#p-sig');
    sel.value = sig;
    p.horizons.forEach((x) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = x + ' days'; b.setAttribute('aria-pressed', String(x) === h);
      b.onclick = () => { h = String(x); hBox.querySelectorAll('button').forEach((y) => y.setAttribute('aria-pressed', y === b)); draw(); };
      hBox.appendChild(b);
    });
    sel.onchange = () => { sig = sel.value; draw(); };
    const signedPct = (v) => v == null ? '<span class="muted">-</span>' : '<span class="' + (v > 0 ? 'up' : v < 0 ? 'down' : '') + '">' + signed(v, 1) + '</span>';
    const winCell = (v, n) => v == null ? '<span class="muted">-</span>' : '<b class="' + (v >= 55 ? 'up' : v <= 45 ? 'down' : '') + '">' + v + '%</b><span class="sub">of ' + n + '</span>';
    function draw() {
      setParams({h: h === '5' ? '' : h, sig});
      main.querySelector('#p-lag').innerHTML = '';
      if (p.lag && p.lag.length) mount('#p-lag', table([
        {key: 'company', label: 'Fund company'},
        {key: 'files', label: 'Files', num: true},
        {key: 'median', label: 'Usual lag', num: true, render: (x) => plural(x.median, 'day')},
        {key: 'max', label: 'Longest', num: true, render: (x) => plural(x.max, 'day')},
      ], p.lag, {sort: 'median'}));
      main.querySelector('#p-sigs').innerHTML = '';
      mount('#p-sigs', table([
        {key: 'name', label: 'Signal', render: (s) => '<b>' + esc(s.name) + '</b><span class="sub">' + esc(s.help) + '</span>'},
        {key: 'side', label: 'Side', render: (s) => '<span class="' + (s.side === 'buy' ? 'up' : 'down') + '">' + (s.side === 'buy' ? 'Buy' : 'Sell') + '</span>'},
        {key: 'fired', label: 'Fired', num: true},
        {key: 'scored', label: 'Scored', num: true, sortValue: (s) => s[h].n, render: (s) => s[h].n},
        {key: 'ret', label: 'Avg change', num: true, sortValue: (s) => s[h].ret, render: (s) => signedPct(s[h].ret)},
        {key: 'vs', label: 'Avg vs QQQ', num: true, sortValue: (s) => s[h].vs, render: (s) => signedPct(s[h].vs)},
        {key: 'win', label: 'Win rate', num: true, sortValue: (s) => s[h].win, render: (s) => winCell(s[h].win, s[h].n)},
      ], p.signals, {}));
      main.querySelector('#p-co').innerHTML = '';
      const cos = p.by_company.filter((c) => c.fired);
      if (cos.length) mount('#p-co', table([
        {key: 'company', label: 'Fund company', render: (c) => esc(c.company)},
        {key: 'fired', label: 'New buys', num: true},
        {key: 'scored', label: 'Scored', num: true, sortValue: (c) => c[h].n, render: (c) => c[h].n},
        {key: 'vs', label: 'Avg vs QQQ', num: true, sortValue: (c) => c[h].vs, render: (c) => signedPct(c[h].vs)},
        {key: 'win', label: 'Win rate', num: true, sortValue: (c) => c[h].win, render: (c) => winCell(c[h].win, c[h].n)},
      ], cos, {sort: 'fired'}));
      else main.querySelector('#p-co').innerHTML = '<p class="empty-sm">No new buys logged yet.</p>';
      const names = Object.fromEntries(p.signals.map((s) => [s.key, s]));
      const log = p.trades.filter((t) => !sig || t.signal === sig);
      main.querySelector('#p-log').innerHTML = '';
      if (!log.length) { main.querySelector('#p-log').innerHTML = '<p class="empty-sm">Nothing logged for this signal yet.</p>'; return; }
      const STATUS = {waiting: 'Waiting for the close after it came in', 'unknown time': 'Unknown arrival time', open: 'Bought, checking in later', 'no price': 'No price (no fund holds it now)'};
      mount('#p-log', table([
        {key: 'date', label: 'Data for', render: (t) => shortDay(t.date) + (t.logged === 'backfill' ? '<span class="sub">backfilled</span>' : '')},
        {key: 'entry_date', label: 'Pretend buy', render: (t) => t.entry_date ? shortDay(t.entry_date) + '<span class="sub">' + (t.lag_days > 1 ? plural(t.lag_days, 'day') + ' late' : 'next close') + '</span>' : '<span class="muted small">' + (t.known_at ? 'In hand ' + inHand(t.known_at) : '-') + '</span>'},
        {key: 'signal', label: 'Signal', render: (t) => '<span class="' + (t.side === 'buy' ? 'up' : 'down') + '">' + esc(names[t.signal].name) + '</span>'},
        {key: 'name', label: 'Stock or area', render: (t) => t.kind === 'stock' ? '<a href="' + stockHref(t.id) + '"><span class="tk">' + esc(tk(t.ticker) || t.name.slice(0, 24)) + '</span></a><span class="sub">' + esc(t.name) + '</span>' : '<b>' + esc(t.name) + '</b>'},
        {key: 'detail', label: 'Why', cls: 'hide-sm', render: (t) => '<span class="muted">' + esc(t.detail) + '</span>'},
        {key: 'res', label: 'Result', num: true, sortValue: (t) => t.results[h] ? t.results[h].vs : null, render: (t) => {
          const r = t.results[h];
          if (!r) return '<span class="muted small">' + esc(STATUS[t.status] || 'Checking in later') + '</span>';
          return signedPct(r.ret) + '<span class="sub">' + signed(r.vs, 1) + ' vs ' + r.bench + (r.win ? ', win' : ', loss') + '</span>';
        }},
      ], log, {sort: 'date', page: 50}));
    }
    draw();
  }

  /* ---------- Build-ups: what managers chose to buy and sell, in shares, over 5 and 20 days ---------- */
  async function buildPage() {
    const b = await get('signals/buildups.json');
    const keys = Object.keys(b.windows);
    if (!keys.length) { page('<h1>Build-ups</h1><p class="empty">Needs at least two days of files.</p>'); return; }
    const pr = params();
    let w = keys.includes(pr.get('w')) ? pr.get('w') : keys[0];
    page('<h1>Build-ups and rotation</h1><p class="lede">What managers chose to buy and sell, counted in shares owned, so a position that only went up in price does not count. ' +
      'Funds that follow an index are left out.</p>' +
      '<div class="controls"><div class="periods" role="group" aria-label="Look back" id="b-w"></div><span class="note" id="b-note"></span></div>' +
      '<h2>Themes managers are building or leaving</h2><p class="note">A company counts when one of its funds moved 1% or more of its money into (or out of) the theme by choice. ' +
      'New investor cash is money people put into all the tracked funds on that theme, index funds too: demand, not a manager\'s choice.</p><div id="b-themes"></div>' +
      '<h2>Money moving between themes</h2><p class="note">Inside one fund: sold one theme, bought another.</p><div id="b-rot"></div>' +
      '<h2>Positions being built</h2><p class="note">"From buying" is how much of the growth came from adding shares, beyond the stock\'s even share of new cash. ' +
      'The bold ones doubled the position and added 2% or more of the fund. Moves paid for by selling something else rank higher than moves paid with cash.</p><div id="b-builds"></div>' +
      '<h2>Positions being cut</h2><p class="note">Sold beyond what was needed to pay investors back.</p><div id="b-trims"></div>' +
      '<h2>How each fund paid for it</h2><p class="note">Percent of the fund\'s size.</p><div id="b-funds"></div>');
    const box = main.querySelector('#b-w');
    keys.forEach((k) => {
      const x = document.createElement('button'); x.type = 'button'; x.textContent = k + ' days'; x.setAttribute('aria-pressed', k === w);
      x.onclick = () => { w = k; box.querySelectorAll('button').forEach((y) => y.setAttribute('aria-pressed', y === x)); draw(); };
      box.appendChild(x);
    });
    const dash = '<span class="muted">-</span>';
    const flow = (v) => !v ? dash : '<span class="' + (v > 0 ? 'up' : 'down') + '">' + (v > 0 ? '+' : '') + money(v) + '</span>';
    const cos = (xs) => xs.length ? '<b>' + xs.length + '</b><span class="sub" style="white-space:normal;max-width:240px">' + esc(xs.join(', ')) + '</span>' : dash;
    const PAID = {rotation: 'Sold other holdings', 'new cash': 'New investor cash', 'own cash': 'Cash on hand'};
    const stockCell = (x) => '<a href="' + stockHref(x.id) + '"><span class="tk">' + esc(tkOrName(x)) + '</span></a><span class="sub">' + esc(x.name) + '</span>';
    const fundCell = (x) => '<a href="' + fundHref(x.fund) + '"><span class="tk">' + esc(x.fund) + '</span></a><span class="sub">' + esc(x.company) + '</span>';
    const fill = (id, cols, rows, opts, none) => {
      const el = main.querySelector(id); el.innerHTML = '';
      if (rows.length) mount(id, table(cols, rows, opts)); else el.innerHTML = '<p class="empty-sm">' + none + '</p>';
    };
    function draw() {
      const d = b.windows[w];
      setParams({w: w === keys[0] ? '' : w});
      main.querySelector('#b-note').textContent = shortDay(d.from) + ' to ' + shortDay(d.to) + ', ' + d.funds + ' manager-run funds' +
        (d.full ? '' : '. Only the first days so far, so read it lightly: the ' + w + '-day view fills in as files add up');
      fill('#b-themes', [
        {key: 'theme', label: 'Theme', render: (t) => '<b>' + esc(t.theme) + '</b>'},
        {key: 'building', label: 'Companies building', sortValue: (t) => t.building.length, render: (t) => cos(t.building)},
        {key: 'trimming', label: 'Companies leaving', sortValue: (t) => t.trimming.length, render: (t) => cos(t.trimming)},
        {key: 'net', label: 'Managers\' net move', num: true, render: (t) => flow(t.net)},
        {key: 'investors', label: 'New investor cash', num: true, render: (t) => flow(t.investors)},
      ], d.themes.filter((t) => t.net || t.investors), {}, 'No theme moves yet.');
      fill('#b-rot', [
        {key: 'from', label: 'Sold'}, {key: 'to', label: 'Bought', render: (r) => '<b>' + esc(r.to) + '</b>'},
        {key: 'usd', label: 'Moved', num: true, render: (r) => money(r.usd)},
        {key: 'companies', label: 'By', sortValue: (r) => r.companies.length, render: (r) => esc(r.companies.join(', '))},
      ], d.rotations, {sort: 'usd', page: 10}, 'No money moved between themes in this window.');
      fill('#b-builds', [
        {key: 'name', label: 'Stock', render: stockCell}, {key: 'fund', label: 'Fund', render: fundCell},
        {key: 'theme', label: 'Theme', cls: 'hide-sm'},
        {key: 'w1', label: 'Share of fund', num: true, render: (x) => (x.new ? 'New' : pct(x.w0, 1)) + ' to ' + (x.big ? '<b>' + pct(x.w1, 1) + '</b>' : pct(x.w1, 1))},
        {key: 'pts', label: 'From buying', num: true, render: (x) => '<span class="up">' + signed(x.pts) + '</span>'},
        {key: 'price_pts', label: 'From price', num: true, cls: 'hide-sm', render: (x) => Math.abs(x.price_pts) < 0.05 ? dash : signed(x.price_pts)},
        {key: 'paid', label: 'Paid with', render: (x) => PAID[x.paid] + (x.rotated && x.rotated < 100 ? '<span class="sub">' + x.rotated + '% from selling</span>' : '')},
        {key: 'days', label: 'Days bought', num: true, cls: 'hide-sm'},
        {key: 'score', label: 'Weight', num: true, render: (x) => x.score.toFixed(1)},
      ], d.builds, {sort: 'score', page: 15}, 'Nothing built up in this window.');
      fill('#b-trims', [
        {key: 'name', label: 'Stock', render: stockCell}, {key: 'fund', label: 'Fund', render: fundCell},
        {key: 'theme', label: 'Theme', cls: 'hide-sm'},
        {key: 'w0', label: 'Share of fund', num: true, render: (x) => pct(x.w0, 1) + ' to ' + (x.left ? pct(x.w1, 1) : 'sold out')},
        {key: 'pts', label: 'From selling', num: true, render: (x) => '<span class="down">' + signed(-x.pts) + '</span>'},
      ], d.trims, {sort: 'pts', page: 15}, 'Nothing cut in this window.');
      fill('#b-funds', [
        {key: 'fund', label: 'Fund', render: fundCell}, {key: 'what', label: 'What it did'},
        {key: 'cash_pct', label: 'Investor cash', num: true, render: (x) => Math.abs(x.cash_pct) < 0.05 ? dash : signed(x.cash_pct)},
        {key: 'bought_pct', label: 'Bought by choice', num: true, render: (x) => x.bought_pct ? '<span class="up">' + pct(x.bought_pct, 1) + '</span>' : dash},
        {key: 'sold_pct', label: 'Sold by choice', num: true, render: (x) => x.sold_pct ? '<span class="down">' + pct(x.sold_pct, 1) + '</span>' : dash},
      ], d.fund_rows, {page: 15}, 'No funds yet.');
    }
    draw();
  }

  /* ---------- Combos: managers' moves point at a category, and its ETF is the pretend buy ---------- */
  async function combosPage() {
    const c = Object.assign({point_combos: [], short_combos: [], short_main: 5, points: [], enough: 5}, await get('combos.json'));
    const b = await get('baskets.json').catch(() => ({rules: [], trades: [], hold: 5}));
    const dash = '<span class="muted">-</span>';
    const pts = (v) => v == null ? dash : '<span class="' + (v > 0 ? 'up' : v < 0 ? 'down' : '') + '">' + signed(v, 1) + '</span>';
    const NAME = Object.fromEntries(c.combos.concat(c.stock_combos, c.point_combos, c.short_combos).map((x) => [x.key, x.name]));
    const STATE = {waiting: 'Waiting to buy', holding: 'Holding', done: 'Done', 'no price': 'No price yet', 'sold early': 'Sold early', practice: 'Practice, not scored', voided: 'Set aside: tracker mistake'};
    page('<h1>Combos</h1><p class="lede">When several managers\' moves point the same way, this pretends to buy what they point at and hold it for a month. ' +
      'Every pretend buy is at the first close after the tracker actually got the data, not the date on the holdings.</p>' +
      '<h2>Buying the category</h2><p class="note">Buys the category\'s ETF. Average after about a month (21 trading days). It should beat both SPY and a category picked at random. Under 20 or so finished trades, treat it as luck.</p><div id="c-score"></div>' +
      '<h2>Buying the group\'s stock</h2><p class="note">Buys the one stock the group agrees on. It should beat both SPY and its own category\'s ETF, or owning the ETF is simpler.</p><div id="c-stocks"></div>' +
      '<h2>One stock for a week</h2><p class="note">Short trades: buys one stock and holds it for a week (5 trading days). It should beat both SPY and QQQ. Started with holdings of Dec 24, 2026.</p><div id="c-short"></div>' +
      '<h2>Baskets</h2><p class="note">Every trading day, each rule buys equal amounts of a whole group at the next close and holds it for a week (5 trading days). Days in a row overlap, so "Separate weeks" is the honest number of tests: under 10 or so, treat it as luck. Nervous days are when the VIX, the market\'s fear gauge, is above its 20-day average.</p><div id="c-baskets"></div><details><summary>Every basket</summary><div id="c-basket-log"></div></details>' +
      '<h2>Topic funds against general funds</h2><p class="note">A topic fund (optics, space) can only own its topic, so buying a stock there is 1 point. A general fund could have bought anything, so it is 2. Sellers take the same points away, and each company counts once per kind. The three groups show which kind of buying is worth following.</p><div id="c-points"></div>' +
      '<h2>Stocks with the most points</h2><p class="note">Managers\' moves over the last 20 trading days, two companies or more. ' + c.enough + ' points with both kinds buying starts a pretend trade.</p><div id="c-top"></div>' +
      '<h2>Where each category stands</h2><p class="note">Buying and selling by general funds over the last 20 trading days (topic funds can only own their topic, so they have no say here). ' + (c.through ? 'Holdings through ' + shortDay(c.through) + '.' : '') + '</p><div id="c-board"></div>' +
      '<h2>Every pretend trade</h2><p class="note">"Got the data" is when the last file needed came in and the rule fired; the pretend buy is the next close after that. "Sold early" is what you would have made leaving once half of the managers behind it turned into sellers.</p><div id="c-log"></div>');
    const cos = (xs) => xs.length ? '<b>' + xs.length + '</b><span class="sub" style="white-space:normal;max-width:240px">' + esc(xs.join(', ')) + '</span>' : dash;
    const m = String(c.main);
    const score = (id, rows, anyLabel, m = String(c.main)) => mount(id, table([
      {key: 'name', label: 'Combo', render: (x) => '<b>' + esc(x.name) + '</b><span class="sub" style="white-space:normal;max-width:340px">' + esc(x.help) + '</span>'},
      {key: 'fired', label: 'Trades', num: true},
      {key: 'n', label: 'Finished', num: true, sortValue: (x) => x[m].n, render: (x) => x[m].n},
      {key: 'ret', label: 'Made', num: true, sortValue: (x) => x[m].ret, render: (x) => pts(x[m].ret)},
      {key: 'spy', label: 'Against SPY', num: true, sortValue: (x) => x[m].spy, render: (x) => pts(x[m].spy)},
      {key: 'any', label: anyLabel, num: true, sortValue: (x) => x[m].any, render: (x) => pts(x[m].any)},
      {key: 'beat', label: 'Beat both', num: true, sortValue: (x) => x[m].beat, render: (x) => x[m].beat == null ? dash : x[m].beat + '%'},
    ], rows, {}));
    score('#c-score', c.combos, 'Against a random category');
    score('#c-stocks', c.stock_combos, 'Against its category ETF');
    score('#c-points', c.point_combos, 'Against its category ETF');
    const isShort = new Set(c.short_combos.map((x) => x.key));
    const end = (t) => t.results[isShort.has(t.combo) ? String(c.short_main) : m];
    score('#c-short', c.short_combos, 'Against QQQ', String(c.short_main));
    if (!b.rules.length) main.querySelector('#c-baskets').innerHTML = '<p class="empty-sm">No baskets yet.</p>';
    else mount('#c-baskets', table([
      {key: 'name', label: 'Basket', render: (x) => '<b>' + esc(x.name) + '</b><span class="sub" style="white-space:normal;max-width:340px">' + esc(x.help) + '</span>'},
      {key: 'days', label: 'Bought', num: true},
      {key: 'weeks', label: 'Separate weeks', num: true},
      {key: 'ret', label: 'Made', num: true, render: (x) => pts(x.ret)},
      {key: 'spy', label: 'Against SPY', num: true, render: (x) => pts(x.spy)},
      {key: 'qqq', label: 'Against QQQ', num: true, render: (x) => pts(x.qqq)},
      {key: 'beat', label: 'Beat both', num: true, render: (x) => x.beat == null ? dash : x.beat + '%'},
      {key: 'nervous', label: 'Nervous days, vs SPY', num: true, cls: 'hide-sm', render: (x) => pts(x.nervous)},
      {key: 'calm', label: 'Calm days, vs SPY', num: true, cls: 'hide-sm', render: (x) => pts(x.calm)},
    ], b.rules, {}));
    const BNAME = Object.fromEntries(b.rules.map((x) => [x.key, x.name]));
    if (!b.trades.length) main.querySelector('#c-basket-log').innerHTML = '<p class="empty-sm">Nothing bought yet.</p>';
    else mount('#c-basket-log', table([
      {key: 'date', label: 'Prices of', render: (t) => shortDay(t.date)},
      {key: 'rule', label: 'Basket', render: (t) => esc(BNAME[t.rule] || t.rule)},
      {key: 'symbols', label: 'What it buys', sortValue: (t) => t.symbols.length, render: (t) => '<b>' + t.symbols.length + '</b><span class="sub" style="white-space:normal;display:block;max-width:420px">' + esc(t.symbols.join(', ')) + '</span>'},
      {key: 'status', label: 'Status', render: (t) => ({waiting: 'Waiting to buy', holding: 'Holding', done: 'Done', 'prices coming': 'Prices coming'}[t.status] || esc(t.status)) + (t.buy ? '<span class="sub">bought ' + shortDay(t.buy) + '</span>' : '')},
      {key: 'ret', label: 'Made', num: true, render: (t) => pts(t.ret)},
      {key: 'spy', label: 'Against SPY', num: true, render: (t) => pts(t.spy)},
      {key: 'qqq', label: 'Against QQQ', num: true, render: (t) => pts(t.qqq)},
    ], b.trades, {page: 24}));
    if (!c.points.length) main.querySelector('#c-top').innerHTML = '<p class="empty-sm">No stock has been bought by two companies yet.</p>';
    else mount('#c-top', table([
      {key: 'name', label: 'Stock', render: (x) => '<a href="' + stockHref(x.id) + '"><span class="tk">' + esc(tkOrName(x)) + '</span></a><span class="sub">' + esc(x.name) + '</span>'},
      {key: 'theme', label: 'Category', cls: 'hide-sm'},
      {key: 'points', label: 'Points', num: true, render: (x) => '<b>' + x.points + '</b>'},
      {key: 'topic', label: 'Topic funds from', sortValue: (x) => x.topic.length, render: (x) => cos(x.topic)},
      {key: 'general', label: 'General funds from', sortValue: (x) => x.general.length, render: (x) => cos(x.general)},
      {key: 'selling', label: 'Selling', sortValue: (x) => x.selling.length, render: (x) => cos(x.selling)},
    ], c.points, {sort: 'points', page: 10}));
    mount('#c-board', table([
      {key: 'theme', label: 'Category', render: (x) => '<b>' + esc(x.theme) + '</b><span class="sub">' + esc(x.etf) + '</span>'},
      {key: 'buying', label: 'Companies buying', sortValue: (x) => x.buying.length, render: (x) => cos(x.buying)},
      {key: 'selling', label: 'Companies selling', sortValue: (x) => x.selling.length, render: (x) => cos(x.selling)},
      {key: 'top_stock', label: 'Most on one stock', num: true, render: (x) => x.top_stock || dash},
      {key: 'rotating', label: 'Rotating in', num: true, render: (x) => x.rotating || dash},
      {key: 'gap', label: 'ETF against SPY', num: true, render: (x) => pts(x.gap)},
      {key: 'flow', label: 'Investor money', num: true, render: (x) => x.flow == null ? dash : signed(x.flow, 1)},
    ], c.board, {}));
    if (!c.trades.length) { main.querySelector('#c-log').innerHTML = '<p class="empty-sm">Nothing has fired yet.</p>'; return; }
    const res = (r, stock, qqq) => r ? pts(r.ret) + '<span class="sub">' + signed(r.spy, 1) + ' vs SPY' + (r.any == null ? '' : ', ' + signed(r.any, 1) + (stock ? (qqq ? ' vs QQQ' : ' vs its ETF') : ' vs random')) + '</span>' : dash;
    mount('#c-log', table([
      {key: 'date', label: 'Holdings of', render: (t) => shortDay(t.date)},
      {key: 'known_at', label: 'Got the data', render: (t) => inHand(t.known_at) + (t.late > 0 ? '<span class="sub">cost ' + plural(t.late, 'trading day') + '</span>' : '')},
      {key: 'combo', label: 'Combo', render: (t) => esc(NAME[t.combo] || t.combo)},
      {key: 'symbol', label: 'Pretend buy', render: (t) => (t.kind === 'stock' ? '<a href="' + stockHref(t.id) + '"><span class="tk">' + esc(t.symbol || t.name) + '</span></a>' : '<b>' + esc(t.symbol) + '</b>') + '<span class="sub">' + esc(t.theme) + '</span>'},
      {key: 'detail', label: 'Why', cls: 'hide-sm', render: (t) => '<span style="white-space:normal;display:block;min-width:200px">' + esc(t.detail) + '<span class="sub" style="white-space:normal">' + esc(t.companies.join(', ')) + '</span></span>'},
      {key: 'status', label: 'Status', render: (t) => STATE[t.status] + (t.buy ? '<span class="sub">bought ' + shortDay(t.buy) + '</span>' : '')},
      {key: 'm', label: 'Result', num: true, sortValue: (t) => (end(t) || {}).spy, render: (t) => res(end(t), t.kind === 'stock', isShort.has(t.combo)) + (isShort.has(t.combo) ? '<span class="sub">after a week</span>' : '')},
      {key: 'early', label: 'Sold early', num: true, cls: 'hide-sm', sortValue: (t) => (t.early || {}).spy, render: (t) => t.early && t.early.ret != null ? res(t.early, t.kind === 'stock') : dash},
    ], c.trades, {page: 25}));
  }

  /* ---------- Pretend account: three teams, the one being tested (collector/votes.py) ---------- */
  async function votesPage() {
    const v = await get('votes.json'), c = v.coverage, w = v.waiting;
    const NAME = {strength: 'Strength', fame: 'Fame', managers: 'Managers'};
    const LONG = {strength: 'Stocks already climbing: how far they beat SPY over a year and over 6 months, and how far they are above their 200-day average, plus a little for being in the news.',
      fame: 'Stocks big outlets keep naming inside their articles, over 21 trading days.',
      managers: 'Stocks where managers act out of character: more buyers than usual, more first-time buyers, bigger bets than usual, and positions growing inside their funds.'};
    const PARTS = {strength: ['1 year', '6 months', '200 days', 'News'], fame: ['News'], managers: ['First-time buyers', 'More buyers', 'Bigger bets', 'Conviction']};
    const dash = '<span class="muted">-</span>', pct = (x) => x.toFixed(1) + '%';
    const pts = (x) => x == null ? dash : '<span class="' + (x > 0 ? 'up' : x < 0 ? 'down' : '') + '">' + signed(x, 1) + '</span>';
    const end = (k) => v.lines[k] && v.lines[k].length ? v.lines[k][v.lines[k].length - 1][1] : null;
    const box = (label, value, note) => '<li style="flex:1 1 200px"><span class="v">' + value + '</span><span class="k">' + label + '</span><span class="k">' + note + '</span></li>';
    const stock = (x) => (x.id ? '<a href="' + stockHref(x.id) + '"><b>' + esc(x.ticker) + '</b></a>' : '<b>' + esc(x.ticker) + '</b>') + '<span class="sub">' + esc(x.name) + '</span>';
    const team = (x) => Object.keys(NAME).filter((k) => x.votes[k]).map((k) => NAME[k] + ' <span class="muted">' + x.votes[k] + '</span>').join(', ');
    const count = (x) => Object.values(x.votes).reduce((a, b) => a + b, 0);
    const list = (xs) => xs.length ? '<span style="white-space:normal;display:block;max-width:420px">' + xs.map(([s, k]) => esc(s) + (k > 1 ? ' <span class="muted">x' + k + '</span>' : '')).join(', ') + '</span>' : dash;
    const next = v.teams.map((x) => x.next).filter(Boolean).sort()[0];
    const ahead = v.start ? ((1 + end('account') / 100) / (1 + end('spy') / 100) - 1) * 100 : null;
    page('<h1>Pretend account</h1><p class="lede">The strategy being tested since Dec 27, 2026. Three teams pick stocks for three different reasons, because they tend to be good at different times. No real money.</p>' +
      (v.problem ? '<p class="empty">Waiting to decide: ' + esc(v.problem) + '.</p>' : '') +
      '<ul class="facts">' +
      (v.start ? box('Account', signed(end('account'), 1), '$' + int(v.money) + ' is now $' + int(v.value) + ', since ' + day(v.start)) +
        box('SPY since then', signed(end('spy'), 1), 'QQQ ' + signed(end('qqq'), 1)) + box('Ahead of SPY', signed(ahead, 1), 'The number that matters')
        : box('Account', 'Starts at the next close', '$' + int(v.money) + ' of pretend money')) +
      (next ? box('Next check', shortDay(next), 'A few small checks a week') : '') +
      (c ? box('Full days of fund data', c.since ? 'Day ' + c.done + ' of ' + c.goal : 'Not started', c.since ? 'Since ' + shortDay(c.since) + '. Day ' + c.goal + ' is likely ' + day(c.likely) + '.' : 'The ' + c.goal + '-day clock starts once a full week runs with nothing to fix.') : '') + '</ul>' +
      '<div id="v-line"></div>' +
      '<h2>The three teams</h2><p class="note">Every ' + v.split_every + ' trading days the money is split again, and calmer teams get more of it.</p><div id="v-teams"></div>' +
      (w.versions ? '<h2>Orders for the next close</h2><p class="note">' + (v.start ? plural(w.versions, 'mini-account') + ' checked' : 'Decided') + ' with prices through ' + shortDay(w.date) + '. Share is of all the money.</p><div id="v-wait"></div>' : '') +
      '<h2>What it owns</h2><div id="v-held"></div>' +
      '<h2>What each check changed</h2><p class="note">x3 means 3 of the team\'s 24 mini-accounts made the same trade.</p><div id="v-log"></div>' +
      '<h2>Each team\'s favorites right now</h2><p class="note">Out of ' + int(v.scored) + ' US stocks that tracked funds own, with prices through ' + shortDay(v.judged) + '. Each number is the stock\'s place among all of them, 100 is best. One that isn\'t owned is next in line, or too many like it are owned already.</p>' +
      '<div class="periods" role="group" aria-label="Team" id="v-pick">' + v.teams.map((x, i) => '<button type="button" data-k="' + x.key + '" aria-pressed="' + !i + '">' + NAME[x.key] + '</button>').join('') + '</div><p class="note" id="v-long"></p><div id="v-board"></div>' +
      '<div id="v-pair"></div><div id="v-trio"></div>' +
      '<h2>How it works</h2><p class="note">All three teams only buy stocks among the 60% that the most active managers own. Nobody knows the best settings, so each team is split into 24 mini-accounts with 10, 20 or 30 stocks, at most 3 or 4 that move alike, checked every 21 or 42 trading days. ' +
      'A stock more of them pick is a bigger position. Buying and selling cost ' + v.cost + '%. News through ' + shortDay(v.news_through) + ', manager reports through ' + esc(v.managers_through) + '.</p>' +
      '<p class="note">In a test on 2020 to 2026, with companies that failed or were bought included, it beat SPY by about 6.3 points a year. Most of that came in 2020 and since 2024: in 2021 to 2023 it was about 2.4 a year. It fell a bit more than SPY did in March 2020, and lost to SPY in about 3 of every 10 quarters. The rules were picked knowing those years, so only what happens from here on counts. Not investment advice.</p>');
    if (v.start && v.lines.account.length > 1) lineChart(main.querySelector('#v-line'), [{name: 'Pretend account', short: 'Account', color: FUND_COLORS[0], points: v.lines.account},
      {name: BENCH.SPY.label, short: 'SPY', color: BENCH.SPY.color, dash: BENCH.SPY.dash, points: v.lines.spy},
      {name: BENCH.QQQ.label, short: 'QQQ', color: BENCH.QQQ.color, dash: BENCH.QQQ.dash, points: v.lines.qqq}], {fmt: (x) => signed(x, 1), zero: true, label: 'Pretend account against the market'});
    mount('#v-teams', table([
      {key: 'key', label: 'Team', render: (x) => '<b>' + NAME[x.key] + '</b><span class="sub" style="white-space:normal;display:block;max-width:300px">' + esc(x.why) + '</span>'},
      {key: 'share', label: 'Share of the money', num: true, render: (x) => pct(x.share)},
      {key: 'ret', label: 'Made', num: true, render: (x) => pts(x.ret)},
      {key: 'owns', label: 'Stocks', num: true, cls: 'hide-sm'},
      {key: 'next', label: 'Next check', cls: 'hide-sm', render: (x) => x.next ? shortDay(x.next) : dash}], v.teams, {}));
    const trend = {key: 'trend', label: 'Trend', cls: 'hide-sm', render: (x) => esc(x.trend || '-')};
    const who = {key: 'votes', label: 'Picked by', sortValue: count, render: team};
    if (w.versions) mount('#v-wait', table([{key: 'ticker', label: 'Stock', render: stock}, trend, who,
      {key: 'share', label: 'Share', num: true, render: (x) => pct(x.share)}], w.stocks, {sort: 'share', page: 25}));
    if (!v.held.length) main.querySelector('#v-held').innerHTML = '<p class="empty-sm">Nothing yet. The first orders fill at the next close.</p>';
    else mount('#v-held', table([{key: 'ticker', label: 'Stock', render: stock}, trend, who,
      {key: 'share', label: 'Share', num: true, render: (x) => pct(x.share)},
      {key: 'since', label: 'Since', cls: 'hide-sm', render: (x) => shortDay(x.since)},
      {key: 'ret', label: 'Made', num: true, render: (x) => pts(x.ret)}], v.held, {sort: 'share', page: 30}));
    mount('#v-log', table([
      {key: 'date', label: 'Day', render: (x) => shortDay(x.date) + '<span class="sub">' + NAME[x.team] + ', ' + x.versions + ' checked</span>'},
      {key: 'bought', label: 'Bought', sortValue: (x) => x.bought.length, render: (x) => list(x.bought)},
      {key: 'sold', label: 'Sold', sortValue: (x) => x.sold.length, render: (x) => list(x.sold)}], v.changes, {page: 9}));
    const draw = (k) => {
      const t = v.teams.find((x) => x.key === k);
      main.querySelector('#v-long').textContent = LONG[k];
      mount('#v-board', table([{key: 'ticker', label: 'Stock', render: (x) => stock(x) + (x.owned ? '<span class="sub">owned</span>' : '')}, trend,
        {key: 'place', label: 'Overall', num: true, render: (x) => '<b>' + x.place.toFixed(1) + '</b>'},
        ...PARTS[k].map((label, i) => ({key: 'p' + i, label, num: true, cls: i > 1 ? 'hide-sm' : '', sortValue: (x) => x.parts[i], render: (x) => x.parts[i]}))], t.board, {sort: 'place', page: 15}));
    };
    main.querySelector('#v-pick').onclick = (e) => {
      const b = e.target.closest('button');
      if (b) { main.querySelectorAll('#v-pick button').forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(b.dataset.k); }
    };
    draw(v.teams[0].key);
    pairPart('pair').then(() => pairPart('trio'));
  }

  /* The second and third account, two teams side by side (collector/pair.py) and the same with two helpers (trio.py): short parts on the pretend account's page */
  async function pairPart(which) {
    const spot = main.querySelector('#v-' + which), third = which === 'trio', Word = third ? 'Third account' : 'Second account';
    let p = null;
    try { p = await get(which + '.json'); } catch (e) { return; }
    if (!spot || !main.contains(spot)) return;
    const end = (k) => p.lines[k] && p.lines[k].length ? p.lines[k][p.lines[k].length - 1][1] : null;
    const box = (label, value, note) => '<li style="flex:1 1 200px"><span class="v">' + value + '</span><span class="k">' + label + '</span><span class="k">' + note + '</span></li>';
    const NAME = {climb: 'Climbing', research: 'Research'};
    spot.innerHTML = (third ? '<h2>A third account: the same two teams with two helpers</h2><p class="note">Started Dec 28, 2026. Like the second account, but companies that big outlets write about a lot get a small boost, and stocks that fund managers barely own are left out. In the test on 2012 to 2026 that made the ride much calmer (worst 12 months 13 points behind SPY instead of 31) and beat SPY by about 8.2 points a year instead of about 7.1. The helpers were found by looking at those same years, so expect less.</p>'
      : '<h2>A second account, for comparison</h2><p class="note">Started Dec 28, 2026. Two teams with half the money each: 30 stocks that are already climbing, and 30 big companies that spend a lot on research for what they cost. They tend to have their bad years at different times. It is separate from the account above. In a test on 2012 to 2026 it beat SPY by about 7.2 points a year and was ahead in 12 of 15 years, but it was the best of many tries, so what counts is what happens from here.</p>') +
      (p.problem ? '<p class="empty">Waiting to decide: ' + esc(p.problem) + '.</p>' : '') + '<ul class="facts">' +
      (p.start ? box(Word, signed(end('account'), 1), '$' + int(p.money) + ' is now $' + int(p.value) + ', since ' + day(p.start)) + box('SPY since then', signed(end('spy'), 1), 'QQQ ' + signed(end('qqq'), 1)) +
        box('Climbing team', signed(end('climb'), 1), 'Stocks already climbing') + box('Research team', signed(end('research'), 1), 'Cheap for the research they do')
        : box(Word, 'Starts at the next close', '$' + int(p.money) + ' of pretend money')) + '</ul><div id="' + which + '-line"></div><div id="' + which + '-held"></div>';
    if (p.start && p.lines.account.length > 1) lineChart(spot.querySelector('#' + which + '-line'), [{name: Word, short: third ? 'Third' : 'Second', color: FUND_COLORS[0], points: p.lines.account},
      {name: BENCH.SPY.label, short: 'SPY', color: BENCH.SPY.color, dash: BENCH.SPY.dash, points: p.lines.spy}], {fmt: (x) => signed(x, 1), zero: true, label: Word + ' against SPY'});
    mount('#' + which + '-held', table([{key: 'ticker', label: p.start ? 'Owns' : 'Will buy', render: (x) => (x.id ? '<a href="' + stockHref(x.id) + '"><b>' + esc(x.ticker) + '</b></a>' : '<b>' + esc(x.ticker) + '</b>') + '<span class="sub">' + esc(x.name) + '</span>'},
      {key: 'teams', label: 'Team', sortValue: (x) => x.teams.join(), render: (x) => x.teams.map((k) => NAME[k]).join(', ')},
      {key: 'share', label: 'Share', num: true, render: (x) => x.share.toFixed(1) + '%'}], p.held, {sort: 'share', page: 10}));
  }

  /* "Paused" under a page's first lines, when its strategy is not being tested right now (collector/paused.py) */
  async function pausedNote(what, text) {
    const s = await get('summary.json').catch(() => ({})), lede = main.querySelector('.lede');
    if (lede && s.paused && s.paused.what.includes(what)) lede.insertAdjacentHTML('afterend', '<p class="empty"><b>Paused since ' + day(s.paused.since) + '.</b> ' + text + ' The one being tested is the <a href="#/account">pretend account</a>.</p>');
  }

  /* ---------- Trends: two pretend accounts, each with its own list. The first has 100 topics (collector/trends.py),
     the second the 315 trends of the whole market and a rule against loners (collector/niches.py). ---------- */
  async function trendsPage() {
    const first = await get('trends.json');
    let second = null;
    try { second = await get('niches.json'); } catch (e) { /* not there yet */ }
    const two = second && params().get('account') !== '1', t = two ? second : first;
    const word = two ? 'trend' : 'topic', Word = two ? 'Trend' : 'Topic', all = two ? t.board.length + t.unscored.length : 100;
    const off = ((await get('summary.json').catch(() => ({}))).paused || {what: []}).what.includes(two ? 'niches' : 'trends');
    const made = (x) => x.start ? signed(x.lines.account[x.lines.account.length - 1][1], 1) : off ? 'paused' : 'starts at the next close';
    const dash = '<span class="muted">-</span>', c = t.coverage;
    const pts = (v) => v == null ? dash : '<span class="' + (v > 0 ? 'up' : v < 0 ? 'down' : '') + '">' + signed(v, 1) + '</span>';
    const score = (v) => v == null ? dash : Math.round(v * 100) + '%';
    const names = (xs) => '<span class="sub" style="white-space:normal;display:block;max-width:320px">' + esc(xs.join(', ')) + '</span>';
    const name = (x) => '<b>' + esc(x.topic) + '</b><span class="sub">' + esc(x.area) + '</span>';
    const end = (k) => t.lines[k] && t.lines[k].length ? t.lines[k][t.lines[k].length - 1][1] : null;
    const box = (label, value, note) => '<li style="flex:1 1 200px"><span class="v">' + value + '</span><span class="k">' + label + '</span><span class="k">' + note + '</span></li>';
    page('<h1>Trends</h1><p class="lede">' + (two ? 'The whole market in ' + all + ' trends' : '100 topics') + ', each scored every day on how well it is beating the market, and a pretend account that owns the best ' + t.spots + '. No real money.</p>' +
      (second ? '<div class="periods" role="group" aria-label="Account" id="t-which"><button type="button" data-a="2" aria-pressed="' + two + '">Whole market, no loners (' + made(second) + ')</button><button type="button" data-a="1" aria-pressed="' + !two + '">First 100 topics (' + made(first) + ')</button></div>' +
        '<p class="note">Two accounts with the same score, rules and money. The first mostly holds AI topics. The second covers the whole market and skips loners: a trend that looks good while under ' + second.loner_under + '% of the other trends in its area are beating SPY.</p>' : '') +
      '<ul class="facts">' +
      box('Full days of fund data', c.since ? 'Day ' + c.done + ' of ' + c.goal : 'Not started', !c.since ? 'The ' + c.goal + '-day clock was reset. Day 1 starts once every area of the market is covered.' : c.done >= c.goal ? 'Time for the big review.' : 'Trading days with a file from every fund, since ' + shortDay(c.since) + '. Day ' + c.goal + ' is likely ' + day(c.likely) + '.' + (c.missed.length ? ' Not counted: ' + c.missed.map(shortDay).join(', ') + '.' : '')) +
      box('Pretend account', t.start ? signed(end('account'), 1) : off ? 'Paused' : 'Starts at the next close', t.start ? '$' + int(t.money) + ' is now $' + int(t.value) + ', bought ' + day(t.start) : '$' + int(t.money) + ', ' + t.spots + ' equal spots') +
      (t.start ? box('SPY since then', signed(end('spy'), 1), 'QQQ ' + signed(end('qqq'), 1)) + box('Average ' + word + ' since then', signed(end('topics'), 1), 'All of them owned equally, the fair test') : '') + '</ul>' +
      '<div id="t-line"></div>' +
      (t.waiting.length ? '<h2>Orders for the next close</h2><p class="note">Decided from prices of ' + shortDay(t.waiting[t.waiting.length - 1].date) + '. They fill at the first close after the tracker had the data.</p><div id="t-wait"></div>' : '') +
      (off && !t.start ? '' : '<h2>What it owns</h2><div id="t-held"></div>' +
      '<h2>What it sold</h2><div id="t-closed"></div>') +
      '<h2>All ' + all + ' ' + word + 's</h2><p class="note">The score is the share of 32 simple trend rules that say yes. ' + t.buy_at + '% or more, with the price trend up, can be bought. Under ' + t.sell_under + '% is sold. "On, but slipping" has a high score but fell under one of its averages, so it can\'t be bought. Prices through ' + shortDay(t.through) + '.' +
        (two ? ' <b>Area rising</b> is how many of the scored trends in the same area are beating SPY over 3 months. When most are, the whole area is moving. When few are, it may be luck or one stock. ' +
          t.unscored.length + ' trends have fewer than 3 US stocks to go by, so they get no score.' : '') + '</p>' +
      '<div class="controls"><select id="t-area" aria-label="Area"><option value="">All areas</option></select></div><div id="t-board"></div>' +
      '<div id="t-list"></div>' +
      '<h2>The account\'s rules</h2><p class="note">Each spot gets equal money. A spot with nothing in it sits in SPY. At most ' + t.per_area + ' ' + word + 's from one area. ' + (two ? 'A loner is not bought. ' : '') + 'A ' + word + ' is sold when its score drops under ' + t.sell_under + '% or it is up ' + t.take + '%, and can\'t be bought back for 5 trading days. Buying and selling cost ' + t.cost + '% each. ' +
      'The rules were tested on old prices, where ' + (two ? 'the stocks are the ones funds own now' : 'the topics were picked knowing what had already gone up') + ', so only what happens from here on counts.</p>');
    await pausedNote(two ? 'niches' : 'trends', 'The trends are still scored every day, but this page\'s accounts don\'t buy.');
    const which = main.querySelector('#t-which');
    if (which) which.onclick = (e) => { const b = e.target.closest('button'); if (b && b.getAttribute('aria-pressed') !== 'true') { setParams({account: b.dataset.a === '1' ? '1' : '', area: ''}); trendsPage(); } };
    trendList(main.querySelector('#t-list'));
    const line = main.querySelector('#t-line');
    if (t.start && t.lines.account.length > 1) lineChart(line, [{name: 'Pretend account', short: 'Account', color: FUND_COLORS[0], points: t.lines.account},
      {name: 'Average ' + word, short: Word + 's', color: FUND_COLORS[1], points: t.lines.topics},
      {name: BENCH.SPY.label, short: 'SPY', color: BENCH.SPY.color, dash: BENCH.SPY.dash, points: t.lines.spy},
      {name: BENCH.QQQ.label, short: 'QQQ', color: BENCH.QQQ.color, dash: BENCH.QQQ.dash, points: t.lines.qqq}], {fmt: (v) => signed(v, 1), zero: true, label: 'Pretend account against the market'});
    if (t.waiting.length) mount('#t-wait', table([
      {key: 'action', label: 'Order', render: (x) => '<span class="' + (x.action === 'buy' ? 'up' : 'down') + '">' + (x.action === 'buy' ? 'Buy' : 'Sell') + '</span>'},
      {key: 'topic', label: Word, render: name}, {key: 'reason', label: 'Why'},
      {key: 'stocks', label: 'Stocks', sortValue: (x) => x.stocks.length, render: (x) => x.stocks.length ? names(x.stocks) : dash},
    ], t.waiting, {}));
    if (off && !t.start) { /* nothing was ever bought */ }
    else if (!t.held.length) main.querySelector('#t-held').innerHTML = '<p class="empty-sm">Nothing yet. The first orders fill at the next close.</p>';
    else mount('#t-held', table([
      {key: 'topic', label: Word, render: name},
      {key: 'bought', label: 'Bought', render: (x) => shortDay(x.bought) + '<span class="sub">' + plural(x.days, 'trading day') + '</span>'},
      {key: 'score', label: 'Score now', num: true, render: (x) => score(x.score) + (x.leaving ? '<span class="sub">selling next</span>' : '')},
      {key: 'ret', label: 'Made', num: true, render: (x) => pts(x.ret)},
      {key: 'spy', label: 'Against SPY', num: true, render: (x) => pts(x.spy)},
      {key: 'stocks', label: 'Stocks', cls: 'hide-sm', sortValue: (x) => x.stocks.length, render: (x) => names(x.stocks)},
    ], t.held, {sort: 'ret'}));
    if (off && !t.start) { /* nothing was ever sold */ }
    else if (!t.closed.length) main.querySelector('#t-closed').innerHTML = '<p class="empty-sm">Nothing sold yet.</p>';
    else mount('#t-closed', table([
      {key: 'topic', label: Word, render: name},
      {key: 'sold', label: 'Sold', render: (x) => shortDay(x.sold) + '<span class="sub">bought ' + shortDay(x.bought) + '</span>'},
      {key: 'reason', label: 'Why'},
      {key: 'ret', label: 'Made', num: true, render: (x) => pts(x.ret)},
      {key: 'spy', label: 'Against SPY', num: true, render: (x) => pts(x.spy)},
    ], t.closed, {page: 25}));
    const pick = main.querySelector('#t-area'), pr = params();
    pick.innerHTML += [...new Set(t.board.map((x) => x.area))].sort().map((a) => '<option>' + esc(a) + '</option>').join('');
    pick.value = pr.get('area') || '';
    const draw = () => mount('#t-board', table([
      {key: 'topic', label: Word, render: (x) => '<b>' + esc(x.topic) + '</b><span class="sub" style="white-space:normal;display:block;max-width:300px">' + esc(x.help) + '</span>'},
      {key: 'area', label: 'Area', cls: 'hide-sm'},
      {key: 'score', label: 'Score', num: true, render: (x) => '<b>' + score(x.score) + '</b>' + (x.was == null ? '' : '<span class="sub">' + score(x.was) + ' a week ago</span>')},
      {key: 'state', label: 'State'},
      ...(two ? [{key: 'area_up', label: 'Area rising', sortValue: (x) => x.area_up / x.area_all, render: (x) => x.area_up + ' of ' + x.area_all + (x.loner ? '<span class="sub">loner</span>' : '')}] : []),
      {key: 'lead', label: '3 months, against SPY', num: true, render: (x) => pts(x.lead)},
      {key: 'stocks', label: 'Stocks that count', cls: 'hide-sm', sortValue: (x) => x.stocks.length, render: (x) => names(x.stocks)},
    ], t.board.filter((x) => !pick.value || x.area === pick.value), {sort: 'score', page: 30}));
    pick.onchange = () => { setParams({account: second && !two ? '1' : '', area: pick.value}); draw(); };
    draw();
  }

  /* Every owned stock under its trend, with what was added and sold out (collector/trend_list.py). */
  async function trendList(box) {
    let l;
    try { l = await get('trend_list.json'); } catch (e) { box.innerHTML = ''; return; }
    if (!box.isConnected) return;
    const rows = l.trends.flatMap((t) => t.stocks.map((x) => ({id: x[0], ticker: x[1], name: x[2], funds: x[3], since: x[4], trend: t.trend, area: t.area})));
    const link = (x) => '<a href="' + stockHref(x.id) + '"><b>' + esc(tk(x.ticker) || x.name) + '</b></a>' + (x.ticker ? '<span class="sub">' + esc(x.name) + '</span>' : '');
    const verb = {added: 'Added', 'sold out': 'Sold out', moved: 'Moved', renamed: 'Renamed', 'taken off': 'Taken off'};
    box.innerHTML = '<h2>Every stock the funds own, by trend</h2><p class="note">' + int(l.stocks) + ' stocks, each in one trend, checked every day. A stock is added the day a fund first owns it and taken out when the last fund sells all of it. ' +
      'This is the full list of what funds own. The second pretend account above picks from it. The first one keeps its own 100 topics.</p>' +
      (l.waiting.length ? '<h3>Needs a trend</h3><div id="l-wait"></div>' : '') +
      '<h3>Latest changes</h3><div id="l-log"></div>' +
      '<div class="controls"><select id="l-pick" aria-label="Trend"><option value="">All trends</option></select><input id="l-find" type="search" placeholder="Find a stock" aria-label="Find a stock"></div><div id="l-all"></div>';
    const put = (sel, el) => { const b = box.querySelector(sel); b.innerHTML = ''; b.appendChild(el); };
    if (l.waiting.length) put('#l-wait', table([
      {key: 'name', label: 'Stock', render: link}, {key: 'since', label: 'Since', render: (x) => shortDay(x.since)},
      {key: 'maybe', label: 'Could be', sortValue: (x) => x.maybe[0] || '', render: (x) => esc(x.maybe.join(', ') || '-')}], l.waiting, {page: 20}));
    if (l.log.length) put('#l-log', table([
      {key: 'date', label: 'Date', render: (x) => shortDay(x.date)},
      {key: 'action', label: 'What', render: (x) => '<span class="' + (x.action === 'added' ? 'up' : x.action === 'sold out' ? 'down' : '') + '">' + (verb[x.action] || esc(x.action)) + '</span>'},
      {key: 'name', label: 'Stock', render: (x) => '<b>' + esc(tk(x.ticker) || x.name) + '</b><span class="sub">' + esc(x.name) + '</span>'},
      {key: 'trend', label: 'Trend'}, {key: 'note', label: 'Note', cls: 'hide-sm'}], l.log, {page: 15}));
    else box.querySelector('#l-log').innerHTML = '<p class="empty-sm">No changes yet. The list started ' + day(l.start) + '.</p>';
    const pick = box.querySelector('#l-pick'), find = box.querySelector('#l-find');
    [...new Set(l.trends.map((t) => t.area || 'Other'))].forEach((a) => {
      const g = document.createElement('optgroup'); g.label = a;
      l.trends.filter((t) => (t.area || 'Other') === a).forEach((t) => { const o = document.createElement('option'); o.value = t.trend; o.textContent = t.trend + ' (' + t.stocks.length + ')'; g.appendChild(o); });
      pick.appendChild(g);
    });
    const draw = () => {
      const q = find.value.trim().toLowerCase();
      put('#l-all', table([
        {key: 'name', label: 'Stock', render: link},
        {key: 'trend', label: 'Trend', render: (x) => esc(x.trend) + '<span class="sub">' + esc(x.area) + '</span>'},
        {key: 'funds', label: 'Funds', num: true}, {key: 'since', label: 'On the list since', cls: 'hide-sm', render: (x) => shortDay(x.since)}],
        rows.filter((x) => (!pick.value || x.trend === pick.value) && (!q || (x.ticker + ' ' + x.name).toLowerCase().includes(q))), {sort: 'funds', page: 30}));
    };
    pick.onchange = draw; find.oninput = draw;
    draw();
  }

  /* ---------- Rankings: every stock's buying and selling, ranked many ways ----------
     Reads the month files for the chosen range. Counts are funds (one per fund per side);
     dollars add up each move's estimated dollars. */
  async function rank() {
    const summary = await get('summary.json');
    const all = summary.dates.filter((d) => d <= summary.latest_date);
    const first = all[0], last = all[all.length - 1];
    const SPANS = [['1', '1 day'], ['5', '5 days'], ['22', '1 month'], ['66', '3 months'], ['all', 'All'], ['custom', 'Custom']];
    // [key, label, value of a row, bar kind ('n' counts or '$' dollars), help]
    const RANKS = [
      ['buys', 'Most buying', (r) => r.b, 'n', 'Most funds buying (new buys and added more)'],
      ['sells', 'Most selling', (r) => r.s, 'n', 'Most funds selling (sold out and cut back)'],
      ['new', 'Most new buys', (r) => r.k[0], 'n', 'Most funds buying it for the first time'],
      ['more', 'Most added more', (r) => r.k[1], 'n', 'Most funds adding to it'],
      ['out', 'Most sold out', (r) => r.k[2], 'n', 'Most funds dropping it completely'],
      ['cut', 'Most cut back', (r) => r.k[3], 'n', 'Most funds selling part of it'],
      ['volume', 'Most moves', (r) => r.b + r.s, 'n', 'Most fund moves either way (buys plus sells)'],
      ['netin', 'Most net buying', (r) => r.b - r.s, 'n', 'Buys minus sells, highest first'],
      ['netout', 'Most net selling', (r) => r.s - r.b, 'n', 'Sells minus buys, highest first'],
      ['usdin', 'Most dollars bought', (r) => r.ub, '$', 'Estimated dollars the funds put in'],
      ['usdout', 'Most dollars sold', (r) => r.us, '$', 'Estimated dollars the funds took out'],
      ['usdall', 'Most dollars traded', (r) => r.ub + r.us, '$', 'Dollars bought plus dollars sold'],
      ['usdnetin', 'Most net dollars in', (r) => r.ub - r.us, '$', 'Dollars bought minus dollars sold'],
      ['usdnetout', 'Most net dollars out', (r) => r.us - r.ub, '$', 'Dollars sold minus dollars bought'],
      ['comps', 'Most companies buying', (r) => r.cb, 'n', 'Most different fund companies buying, the herding signal'],
    ];
    const pr = params();
    let span = pr.get('w') || '5', by = pr.get('by') || 'buys', area = pr.get('area') || '', noIdx = !!pr.get('picked');
    if (!SPANS.some((x) => x[0] === span)) span = '5';
    if (!RANKS.some((x) => x[0] === by)) by = 'buys';
    page('<h1>Stock rankings</h1><p class="lede">Every stock the funds bought or sold, ranked the way you pick. The bar is dollars: red sold, blue bought. ' +
      'Dollars are estimates from each fund\'s own files.</p>' +
      '<div class="controls"><div class="periods" role="group" aria-label="Time span" id="r-span"></div>' +
      '<span class="custom-range" hidden><label>From <input type="date" id="r-from"></label><label>To <input type="date" id="r-to"></label></span>' +
      '<span class="note" id="r-range"></span></div>' +
      '<div class="periods rank-by" role="group" aria-label="Rank by" id="r-by"></div>' +
      '<div class="controls"><select id="r-area" aria-label="Area"><option value="">All areas</option></select>' +
      '<label class="check"><input type="checkbox" id="r-idx"> Leave out index funds</label><span class="note" id="r-help"></span></div>' +
      '<div id="r-list"></div>');
    const spanBox = main.querySelector('#r-span'), byBox = main.querySelector('#r-by'), cr = main.querySelector('.custom-range');
    const fIn = main.querySelector('#r-from'), tIn = main.querySelector('#r-to'), areaSel = main.querySelector('#r-area'), idxBox = main.querySelector('#r-idx');
    [fIn, tIn].forEach((x) => { x.min = first; x.max = last; });
    if (pr.get('from')) fIn.value = pr.get('from');
    if (pr.get('to')) tIn.value = pr.get('to');
    idxBox.checked = noIdx;
    const pills = (box, list, cur, onPick) => list.forEach(([k, label]) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === cur);
      b.onclick = () => { box.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); onPick(k); };
      box.appendChild(b);
    });
    pills(spanBox, SPANS, span, (k) => { span = k; draw(); });
    pills(byBox, RANKS, by, (k) => { by = k; draw(); });
    fIn.onchange = tIn.onchange = () => draw();
    areaSel.onchange = () => { area = areaSel.value; draw(); };
    idxBox.onchange = () => { noIdx = idxBox.checked; draw(); };
    let areasFilled = false;
    async function draw() {
      let a, z;
      if (span === 'custom') {
        cr.hidden = false;
        if (!fIn.value) fIn.value = all[Math.max(0, all.length - 5)];
        if (!tIn.value) tIn.value = last;
        a = fIn.value; z = tIn.value; if (a > z) [a, z] = [z, a];
      } else {
        cr.hidden = true;
        const days = span === 'all' ? all : all.slice(-(+span));
        a = days[0]; z = days[days.length - 1];
      }
      setParams({w: span === '5' ? '' : span, from: span === 'custom' ? a : '', to: span === 'custom' ? z : '', by: by === 'buys' ? '' : by, area, picked: noIdx});
      main.querySelector('#r-range').textContent = a === z ? day(z) : shortDay(a) + ' to ' + day(z);
      const R = RANKS.find((x) => x[0] === by);
      main.querySelector('#r-help').textContent = R[4] + '.';
      const months = summary.move_months.filter((m) => m >= a.slice(0, 7) && m <= z.slice(0, 7));
      const files = (await Promise.all(months.map((m) => get('moves/' + m + '.json').catch(() => null)))).filter(Boolean);
      const rows = {}, areaNames = new Set();
      files.forEach((f) => f.moves.forEach(([d, fund, k, s, w, usd]) => {
        if (d < a || d > z) return;
        const fi = f.funds[fund] || ['', ''];
        if (noIdx && fi[1] === 'Confirmer') return;
        const st = f.stocks[s] || ['', '', 0], ar = f.areas[st[2]] || 'Other';
        areaNames.add(ar);
        if (area && ar !== area) return;
        const r = rows[s] = rows[s] || {id: s, t: st[0], n: st[1], ar, buy: new Set(), sell: new Set(), cb: new Set(), kk: [new Set(), new Set(), new Set(), new Set()], ub: 0, us: 0};
        r.kk[k].add(fund);
        if (k < 2) { r.buy.add(fund); r.cb.add(fi[0]); r.ub += usd || 0; } else { r.sell.add(fund); r.us += usd || 0; }
      }));
      if (!areasFilled && areaNames.size) {
        areaSel.innerHTML = '<option value="">All areas</option>' + [...areaNames].sort().map((x) => '<option>' + esc(x) + '</option>').join('');
        areaSel.value = area; areasFilled = true;
      }
      const list = Object.values(rows).map((r) => ({id: r.id, t: r.t, n: r.n, ar: r.ar, b: r.buy.size, s: r.sell.size, cb: r.cb.size,
        k: r.kk.map((x) => x.size), ub: r.ub, us: r.us}))
        .filter((r) => R[2](r) > 0).sort((x, y) => R[2](y) - R[2](x) || (y.b + y.s) - (x.b + x.s) || (y.ub + y.us) - (x.ub + x.us));
      // The bar and Net are always dollars, so a few funds selling a lot outweigh many small buys.
      const mx = Math.max(1, ...list.map((r) => Math.max(r.ub, r.us)));
      const cols = [
        {key: 'n', label: 'Stock', render: (r) => '<a href="' + stockHref(r.id) + '"><span class="tk">' + esc(tk(r.t) || r.n.slice(0, 24)) + '</span></a><span class="sub">' + esc(r.n) + '</span>'},
        {key: 'ar', label: 'Area', cls: 'hide-sm', render: (r) => '<span class="muted">' + esc(r.ar) + '</span>'},
        {key: 'bar', label: 'Dollars sold / bought', noSort: true, cls: 'bar-cell', render: (r) => {
          const sv = r.us, bv = r.ub;
          return '<span class="two"><span class="half l"><i class="neg" style="width:' + (sv / mx * 100).toFixed(1) + '%"></i></span><span class="half r"><i class="pos" style="width:' + (bv / mx * 100).toFixed(1) + '%"></i></span></span>';
        }},
        {key: 's', label: 'Funds selling', num: true, render: (r) => '<span class="down">' + r.s + '</span>'},
        {key: 'b', label: 'Funds buying', num: true, render: (r) => '<span class="up">' + r.b + '</span>'},
        {key: 'us', label: '$ sold', num: true, cls: 'hide-sm', render: (r) => r.us ? '<span class="down">' + money(r.us) + '</span>' : ''},
        {key: 'ub', label: '$ bought', num: true, cls: 'hide-sm', render: (r) => r.ub ? '<span class="up">' + money(r.ub) + '</span>' : ''},
        {key: 'net', label: 'Net $', num: true, sortValue: (r) => r.ub - r.us, render: (r) => {
          const v = r.ub - r.us;
          return '<b class="' + (v > 0 ? 'up' : v < 0 ? 'down' : '') + '">' + (v > 0 ? '+' : v < 0 ? '-' : '') + money(Math.abs(v)) + '</b>';
        }},
      ];
      const box = main.querySelector('#r-list');
      box.innerHTML = '<p class="note">' + plural(list.length, 'stock') + '</p>';
      if (!list.length) { box.innerHTML = '<p class="empty">No stock fits this ranking for these dates.</p>'; return; }
      box.appendChild(table(cols, list, {page: 50}));
    }
    draw();
  }

  /* ---------- Stock page: one bar of buying against selling, any date range ----------
     Reads the month files (moves/YYYY-MM.json) the range needs. Buys = funds that
     bought it new or added more; sells = funds that sold out or cut back. */
  async function stockFlow(box, id, held, summary) {
    const all = summary.dates.filter((d) => d <= summary.latest_date);
    if (!all.length || !summary.move_months) { box.remove(); return; }
    const first = all[0], last = all[all.length - 1];
    const SPANS = [['1', '1 day'], ['5', '5 days'], ['22', '1 month'], ['66', '3 months'], ['all', 'All'], ['custom', 'Custom']];
    let span = params().get('w') || '5', from = params().get('from') || '', to = params().get('to') || '';
    if (!SPANS.some((x) => x[0] === span)) span = '5';
    box.innerHTML = '<h2>Buying and selling</h2><p class="note">How many funds bought this stock (new buys and added more) against how many sold it (sold out and cut back). ' +
      'The bar is out of the ' + plural(Math.max(1, held), 'fund') + ' that hold it.</p>' +
      '<div class="controls"><div class="periods" role="group" aria-label="Time span"></div>' +
      '<span class="custom-range" hidden><label>From <input type="date" class="f-from"></label><label>To <input type="date" class="f-to"></label></span>' +
      '<span class="note f-range"></span></div><ul class="plain area-bars one-bar"></ul><p class="note f-detail"></p>';
    const btns = box.querySelector('.periods'), cr = box.querySelector('.custom-range'), fIn = box.querySelector('.f-from'), tIn = box.querySelector('.f-to');
    [fIn, tIn].forEach((x) => { x.min = first; x.max = last; });
    SPANS.forEach(([k, label]) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === span);
      b.onclick = () => { span = k; btns.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); draw(); };
      btns.appendChild(b);
    });
    fIn.onchange = tIn.onchange = () => draw();
    async function draw() {
      let a, z;
      if (span === 'custom') {
        cr.hidden = false;
        if (!fIn.value) fIn.value = from || all[Math.max(0, all.length - 5)];
        if (!tIn.value) tIn.value = to || last;
        a = fIn.value; z = tIn.value; if (a > z) [a, z] = [z, a];
      } else {
        cr.hidden = true;
        const days = span === 'all' ? all : all.slice(-(+span));
        a = days[0]; z = days[days.length - 1];
      }
      setParams(span === 'custom' ? {w: 'custom', from: a, to: z} : {w: span === '5' ? '' : span});
      box.querySelector('.f-range').textContent = a === z ? day(z) : shortDay(a) + ' to ' + day(z);
      const months = summary.move_months.filter((m) => m >= a.slice(0, 7) && m <= z.slice(0, 7));
      const files = await Promise.all(months.map((m) => get('moves/' + m + '.json').catch(() => null)));
      const sides = [new Set(), new Set()], kinds = [new Set(), new Set(), new Set(), new Set()];
      files.forEach((f) => f && f.moves.forEach(([d, fund, k, s]) => {
        if (s !== id || d < a || d > z) return;
        kinds[k].add(fund); sides[k < 2 ? 0 : 1].add(fund);
      }));
      const b = sides[0].size, s = sides[1].size, net = b - s, mx = Math.max(1, held, b, s);
      box.querySelector('.one-bar').innerHTML = '<li><span class="two"><span class="half l"><i class="neg" style="width:' + (s / mx * 100).toFixed(0) + '%"></i></span>' +
        '<span class="half r"><i class="pos" style="width:' + (b / mx * 100).toFixed(0) + '%"></i></span></span>' +
        '<span class="right"><span class="down">' + s + ' sells</span><span class="up">' + b + ' buys</span><b class="' + (net > 0 ? 'up' : net < 0 ? 'down' : '') + '">' +
        (b + s === 0 ? 'No moves' : net > 0 ? 'Growing' : net < 0 ? 'Shrinking' : 'Even') + '</b></span></li>';
      box.querySelector('.f-detail').textContent = plural(kinds[0].size, 'fund') + ' bought it new, ' + kinds[1].size + ' added more, ' +
        kinds[2].size + ' sold out, ' + kinds[3].size + ' cut back.';
    }
    draw();
  }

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
      (s ? '<p class="summary">' + stockSummary(s, summary) + '</p>' : '') +
      '<p>' + strip(summary, alert ? alert.companies : (s ? s.moved_in : []), heldBy, 'in') + '</p>' + legend(summary) +
      jumpLinks([['moves', 'Recent moves'], ['holders', 'Who holds it']].concat(s ? [['first-h', 'Who got there first']] : []).concat(s && s.neighbors.length ? [['near-h', 'Often held with']] : [])) +
      (s && s.outflow_share >= 25 ? '<p class="notice">' + pct(s.outflow_share, 0) + ' of the tracked dollars in this stock sit in funds that shrank 5% or more over their last 5 files. If they keep shrinking, they sell it. <a href="#/signals?tab=crowding">More on crowding</a></p>' : '') +
      '<section class="card wide flow-card" id="flow"></section>' +
      '<h2 id="moves-h">Recent moves</h2><div id="moves"></div><h2 id="holders-h">Who holds it</h2><div id="holders"></div>' +
      (s ? '<h2 id="first-h">Who got there first</h2><p class="note">The first day each company held it. "From the start" means it already held it when tracking began, so the real first day is earlier. <a href="#/signals">More signals</a></p><div id="first"></div>' : '') +
      (s && s.neighbors.length ? '<h2 id="near-h">Often held with</h2><p class="note">Stocks whose Scout, Picker and Hybrid owners overlap most with this one\'s, allowing for how widely each is held. Stocks with shared owners tend to move together, especially when those funds see money leave.</p><p class="moves">' +
        s.neighbors.map(([j, n, t]) => '<a href="' + stockHref(j) + '">' + esc(tk(t)) + '</a><span class="pct">' + n + ' shared</span>').join('') + '</p>' : '') +
      '<div id="marks"></div>');
    stockFlow(main.querySelector('#flow'), id, s ? s.funds : 0, summary);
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
      const fsBox = document.createElement('div');
      main.querySelector('#first').before(fsBox);
      firstSeenChart(fsBox, s.first_seen, summary);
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
      '</ul>' + '<p class="summary">' + fundSummary(f, stocksHeld) + '</p>' +
      jumpLinks([['perf', 'Performance'], ['hist', 'Holding history'], ['changes', 'Recent changes'], ['tilts', 'Biggest bets'], ['style', 'Style'], ['holdings', 'Holdings'], ['stats', 'Size over time']]) +
      '<h2 id="perf-h">Performance against SPY and QQQ</h2><p class="note"><a href="#/compare?f=' + encodeURIComponent(f.fund) + '">Compare with other funds</a></p><div id="pctl"></div><div id="perf"></div><p class="note" id="perfnote"></p>' +
      '<h2 id="hist-h">Holding history</h2><div class="controls"><select id="hs" aria-label="Stock"></select><span id="hm"></span></div><div id="hist"></div>' +
      '<h2 id="changes-h">Recent changes</h2><div id="changes"></div>' +
      '<h2 id="tilts-h">Biggest bets against the index funds</h2><p class="note">Holdings of 1% or more, by how much bigger the fund\'s weight is than the index funds\' average. <a href="#/signals?tab=bets">Shared big bets</a></p><div id="tilts"></div>' +
      '<h2 id="style-h">Style</h2><div id="style"></div><h2 id="holdings-h">Holdings</h2><div id="holdings"></div>' +
      '<h2 id="stats-h">Size over time</h2><div id="stats"></div>');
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
    let tab = params().get('tab') || '';
    if (!TABS.some((t) => t[0] === tab)) tab = '';
    if (!tab) {
      const HELP = {first: 'Stocks the Scouts and Pickers own that no index fund does yet', bets: 'Stocks several companies hold far more of than the index funds do',
        herding: 'Stocks more companies bought (or sold) together than chance would give', exits: 'Stocks 2 or more companies dropped completely',
        marks: 'What each company says a private share (OpenAI, Databricks) is worth', flows: 'Money moving into and out of each theme\'s funds',
        launches: 'New theme ETFs listing and old ones closing', newbuys: 'How each company\'s brand-new buys have done since',
        crowding: 'Stocks held mostly by funds that are shrinking', styles: 'How different each fund is from the index funds, and how often it trades',
        health: 'Missing days, file checks and how each source is doing'};
      page('<h1>Signals</h1><p class="lede">Ten ways of reading the same daily files, plus a check on the data itself. Pick one. Most get sharper as days of data build up: tracking began ' +
        day(summary.dates[0]) + '.</p><div class="explore">' + TABS.map(([k, label]) => '<a class="tile" href="#/signals?tab=' + k + '"><b>' + esc(label) + '</b><span>' + esc(HELP[k]) + '</span></a>').join('') + '</div>');
      return;
    }
    page('<p class="crumb"><a href="#/signals">Signals</a></p><div id="tabs"></div><div id="tab"></div>');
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
        '<h2>How far apart the prices are</h2><p class="note">Each dot is one company\'s price for one kind of share, shown against the middle price for that company. Dots far apart mean the fund companies disagree on what it is worth.</p><div class="viz" id="dots"></div>' +
        '<h2>Price changes</h2><div id="feed"></div><h2>By company</h2><div id="groups"></div>';
      marksDots(box.querySelector('#dots'), m.groups.filter((g) => g.lines.length > 1));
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
    async crowding(box, summary) {
      const c = await get('signals/crowding.json');
      box.innerHTML = '<p class="lede">When many funds own a big slice of a company, a wave of selling has fewer buyers to absorb it. ' +
        'The first list is the share of each US company that these funds own together, using share counts companies report to the SEC. These ' + summary.funds + ' funds are only part of all owners, so use it to compare stocks, not as a total. ' +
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



  /* When each company first held a stock: one row per bucket, a dot per company. */
  function firstSeenChart(box, rows, summary) {
    if (!rows.length) return;
    const start = summary.dates[0], end = summary.newest_date || summary.latest_date;
    const tds = summary.dates.filter((d) => d >= start && d <= end);
    const W = Math.max(320, main.clientWidth - 40), lw = 92, rowH = 30, H = summary.buckets.length * rowH + 28;
    const x = (d) => lw + (W - lw - 20) * (tds.length > 1 ? Math.max(0, tds.indexOf(d)) / (tds.length - 1) : 0.5);
    let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="When each company first held this stock">';
    summary.buckets.forEach((b, i) => {
      const y = i * rowH + 16;
      svg += '<line class="grid" x1="' + lw + '" x2="' + (W - 20) + '" y1="' + y + '" y2="' + y + '"/>';
      svg += '<text class="tick" x="' + (lw - 10) + '" y="' + (y + 4) + '" text-anchor="end">' + b + '</text>';
      const mine = rows.filter((r) => r[1] === b);
      const stack = {};
      mine.forEach((r) => {
        const key = r[3] ? start : r[2], n = (stack[key] = (stack[key] || 0) + 1) - 1;
        const cx = x(key) + n * 9;
        svg += '<circle class="fs-dot" cx="' + cx + '" cy="' + y + '" r="5" fill="' + (r[3] ? '#fff' : 'var(--c)') + '" stroke="var(--c)" stroke-width="2" style="--c:var(--' + b.toLowerCase() + ')"><title>' +
          esc(r[0] + (r[3] ? ': held from the start' : ': first held ' + day(r[2]))) + '</title></circle>';
      });
    });
    svg += '<text class="tick" x="' + lw + '" y="' + (H - 4) + '">' + esc(shortDay(start)) + '</text><text class="tick" x="' + (W - 20) + '" y="' + (H - 4) + '" text-anchor="end">' + esc(shortDay(end)) + '</text></svg>';
    box.innerHTML = '<div class="chart-wrap">' + svg + '</div><p class="note">Hollow dots: held when tracking began. Filled dots: bought during tracking. Hover a dot for the company.</p>';
  }
  /* Private company prices: each line's price against the group's middle price. */
  function marksDots(box, groups) {
    if (!groups.length) { box.innerHTML = '<p class="empty">No private company has more than one price yet.</p>'; return; }
    const rows = groups.map((g) => {
      const ps = g.lines.map((l) => l.price).sort((a, b) => a - b), mid = ps[Math.floor(ps.length / 2)];
      return {g, pts: g.lines.map((l) => ({l, d: (l.price / mid - 1) * 100}))};
    });
    const ext = Math.max(10, ...rows.flatMap((r) => r.pts.map((p) => Math.abs(p.d))));
    const lim = Math.ceil(ext / 10) * 10;
    const W = Math.max(320, box.clientWidth || 640), lw = W < 560 ? 110 : 220, rowH = 30, H = rows.length * rowH + 30;
    const x = (v) => lw + (W - lw - 16) * (v + lim) / (2 * lim);
    let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="Private company prices compared">';
    [-lim, -lim / 2, 0, lim / 2, lim].forEach((v) => {
      svg += '<line class="grid' + (v === 0 ? ' zero' : '') + '" x1="' + x(v) + '" x2="' + x(v) + '" y1="4" y2="' + (H - 22) + '"/><text class="tick" x="' + x(v) + '" y="' + (H - 6) + '" text-anchor="middle">' + (v > 0 ? '+' : '') + v + '%</text>';
    });
    rows.forEach((r, i) => {
      const y = i * rowH + 18, name = r.g.name.replace(' (private)', '');
      svg += '<text class="tick" x="' + (lw - 10) + '" y="' + (y + 4) + '" text-anchor="end">' + esc(name.length > (W < 560 ? 14 : 30) ? name.slice(0, W < 560 ? 13 : 29) + '…' : name) + '</text>';
      r.pts.forEach((p) => {
        svg += '<circle cx="' + x(p.d).toFixed(1) + '" cy="' + y + '" r="5" fill="#257de0" fill-opacity="0.75" stroke="#fff" stroke-width="1.5"><title>' +
          esc(p.l.company + ', ' + p.l.line + ': ' + price(p.l.price) + ' (' + signed(p.d, 1) + ' from the middle)') + '</title></circle>';
      });
    });
    box.innerHTML = '<div class="chart-wrap">' + svg + '</div>';
  }
  /* ---------- Maps: four pictures of the same data ---------- */
  // Money in or buying = blue, money out or selling = red, nothing = gray (a color-blind safe pair).
  const DIV_POS = [239, 239, 239], DIV_BLUE = [23, 87, 172], DIV_RED = [192, 57, 43];
  function diverge(t) {           // t from -1 (red) to +1 (blue)
    const c = t >= 0 ? DIV_BLUE : DIV_RED, a = Math.min(1, Math.abs(t));
    return 'rgb(' + DIV_POS.map((v, i) => Math.round(v + (c[i] - v) * a)).join(',') + ')';
  }
  const SEQ = ['#eef5fd', '#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e'];
  const seq = (t) => SEQ[Math.max(0, Math.min(SEQ.length - 1, Math.floor(t * SEQ.length)))];
  const inkOn = (rgb) => { const m = rgb.match(/\d+/g); return m && (0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]) < 140 ? '#fff' : 'var(--ink)'; };
  function tipBox(wrap) {
    const tip = document.createElement('div'); tip.className = 'tip'; tip.hidden = true; wrap.appendChild(tip);
    return {
      show(evt, html) {
        const r = wrap.getBoundingClientRect();
        tip.innerHTML = html; tip.hidden = false;
        let x = evt.clientX - r.left + 14, y = evt.clientY - r.top + 14;
        if (x + tip.offsetWidth > r.width) x = evt.clientX - r.left - tip.offsetWidth - 14;
        if (y + tip.offsetHeight > r.height) y = Math.max(0, evt.clientY - r.top - tip.offsetHeight - 14);
        tip.style.left = x + 'px'; tip.style.top = y + 'px';
      },
      hide() { tip.hidden = true; },
    };
  }
  const MAPS = [['money', 'Money map'], ['heat', 'Theme heat map'], ['similar', 'Company look-alikes'], ['network', 'Stock network']];
  async function maps() {
    let view = params().get('view') || 'money';
    if (!MAPS.some((m) => m[0] === view)) view = 'money';
    page('<h1>Maps</h1><p class="lede">The same daily files as pictures. Hover or tap anything for details; click a stock to open it.</p><div id="mtabs"></div><div id="map"></div>');
    const wrap = document.createElement('div'); wrap.className = 'periods tabs';
    MAPS.forEach(([k, label]) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === view);
      b.onclick = () => { view = k; wrap.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); setParams({view: k}); draw(); };
      wrap.appendChild(b);
    });
    main.querySelector('#mtabs').appendChild(wrap);
    const draw = async () => {
      const box = main.querySelector('#map'); box.innerHTML = '<p class="loading">Loading.</p>';
      try { await MAP[view](box); } catch (e) { box.innerHTML = '<p class="empty">' + esc(e.message) + '</p>'; }
    };
    draw();
  }
  function squarify(items, x, y, w, h) {
    // items: [{v}], returns same items with x, y, w, h (squarified treemap)
    const out = [], total = items.reduce((a, b) => a + b.v, 0);
    if (!total || w <= 0 || h <= 0) return out;
    const scale = (w * h) / total;
    let rest = items.map((it) => Object.assign({}, it, {a: it.v * scale}));
    while (rest.length) {
      const short = Math.min(w, h);
      let row = [rest[0]], worst = Infinity;
      for (let i = 1; i <= rest.length; i++) {
        const r = rest.slice(0, i), s = r.reduce((a, b) => a + b.a, 0);
        const wr = Math.max(...r.map((q) => Math.max(short * short * q.a / (s * s), (s * s) / (short * short * q.a))));
        if (wr > worst) break;
        worst = wr; row = r;
      }
      const s = row.reduce((a, b) => a + b.a, 0), thick = s / short;
      let off = 0;
      row.forEach((q) => {
        const len = q.a / thick;
        if (w >= h) out.push(Object.assign(q, {x, y: y + off, w: thick, h: len}));
        else out.push(Object.assign(q, {x: x + off, y, w: len, h: thick}));
        off += len;
      });
      if (w >= h) { x += thick; w -= thick; } else { y += thick; h -= thick; }
      rest = rest.slice(row.length);
    }
    return out;
  }
  const MAP = {
    async money(box) {
      const [all, summary] = await Promise.all([get('stocks.json'), get('summary.json')]);
      let by = params().get('by') || 'value';
      box.innerHTML = '<p class="lede">Every stock as a tile, grouped by theme. Size is the dollars these funds hold (or the number of companies holding it). ' +
        'Color is the last ' + summary.rules.window + ' collection days: <span style="color:rgb(23,87,172);font-weight:600">blue</span> where more companies bought than sold, ' +
        '<span style="color:rgb(192,57,43);font-weight:600">red</span> where more sold, gray where nobody moved. The biggest 25 stocks in each theme get their own tile.</p>' +
        '<div class="controls"><span id="byctl"></span></div><div class="viz" id="tm"></div><div class="scale-legend">' +
        '<span>More selling</span><i style="background:linear-gradient(90deg,' + diverge(-1) + ',' + diverge(0) + ',' + diverge(1) + ')"></i><span>More buying</span></div>';
      const ctl = document.createElement('span'); ctl.className = 'periods';
      [['value', 'Size by dollars'], ['companies', 'Size by companies']].forEach(([k, label]) => {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === by);
        b.onclick = () => { by = k; ctl.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); setParams({view: 'money', by: k === 'value' ? '' : k}); render(); };
        ctl.appendChild(b);
      });
      box.querySelector('#byctl').appendChild(ctl);
      const el = box.querySelector('#tm');
      const render = () => {
        const W = Math.max(320, el.clientWidth), H = Math.round(Math.max(420, Math.min(760, W * 0.62)));
        const size = (s) => by === 'value' ? (s.value || 0) : s.companies;
        const groups = {};
        all.forEach((s) => { if (size(s) > 0) (groups[s.theme || 'Other'] = groups[s.theme || 'Other'] || []).push(s); });
        const themes = Object.entries(groups).map(([t, xs]) => {
          xs.sort((a, b) => size(b) - size(a));
          const top = xs.slice(0, 25), rest = xs.slice(25);
          const items = top.map((s) => ({v: size(s), s}));
          if (rest.length) items.push({v: rest.reduce((a, s) => a + size(s), 0), rest: rest.length, theme: t});
          return {v: items.reduce((a, b) => a + b.v, 0), t, items};
        }).sort((a, b) => b.v - a.v);
        let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="Treemap of stocks by theme">';
        squarify(themes, 0, 0, W, H).forEach((g) => {
          const pad = 2, head = g.h > 40 && g.w > 60 ? 18 : 0;
          svg += '<rect x="' + g.x + '" y="' + g.y + '" width="' + g.w + '" height="' + g.h + '" fill="#fff" stroke="var(--rule)"/>';
          if (head) svg += '<text class="tm-theme" x="' + (g.x + 5) + '" y="' + (g.y + 13) + '">' + esc(g.t.length * 6.5 > g.w - 10 ? g.t.slice(0, Math.max(3, Math.floor((g.w - 10) / 6.5))) + '…' : g.t) + '</text>';
          squarify(g.items, g.x + pad, g.y + head + pad, g.w - 2 * pad, g.h - head - 2 * pad).forEach((c) => {
            if (c.w < 1 || c.h < 1) return;
            let fill = '#e4e7eb', label = '', tipHtml;
            if (c.s) {
              const net = c.s.moved_in.length - c.s.moved_out.length;
              fill = net ? diverge(Math.max(-1, Math.min(1, net / 4))) : 'rgb(' + DIV_POS.join(',') + ')';
              label = tk(c.s.ticker) || c.s.name.slice(0, 10);
            }
            svg += '<rect class="tm-cell" data-i="' + (c.s ? c.s.id : '') + '" data-t="' + esc(g.t) + '" data-rest="' + (c.rest || '') + '" x="' + (c.x + 1) + '" y="' + (c.y + 1) + '" width="' + Math.max(0, c.w - 2) + '" height="' + Math.max(0, c.h - 2) + '" rx="2" fill="' + fill + '"/>';
            if (label && c.w > label.length * 7 + 6 && c.h > 16) svg += '<text class="tm-label" x="' + (c.x + 5) + '" y="' + (c.y + 14) + '" fill="' + inkOn(fill) + '">' + esc(label) + '</text>';
          });
        });
        svg += '</svg>';
        el.innerHTML = '<div class="chart-wrap">' + svg + '</div>';
        const cw = el.querySelector('.chart-wrap'), tip = tipBox(cw);
        const byId = Object.fromEntries(all.map((s) => [s.id, s]));
        cw.querySelectorAll('.tm-cell').forEach((r) => {
          const s = byId[r.dataset.i];
          const html = s ? '<div class="tip-date">' + esc(tk(s.ticker)) + ' ' + esc(s.name) + '</div><div>' + esc(s.theme) + '</div><div>' + val(s.value, s.value_est) + ' held, ' + plural(s.companies, 'company', 'companies') + '</div>' +
            (s.moved_in.length ? '<div class="up">Bought: ' + s.moved_in.map(esc).join(', ') + '</div>' : '') + (s.moved_out.length ? '<div class="down">Sold: ' + s.moved_out.map(esc).join(', ') + '</div>' : '')
            : '<div class="tip-date">' + esc(r.dataset.t) + '</div><div>' + r.dataset.rest + ' smaller stocks</div>';
          r.addEventListener('pointermove', (e) => tip.show(e, html));
          r.addEventListener('pointerleave', () => tip.hide());
          if (s) r.addEventListener('click', () => { location.hash = stockHref(s.id); });
        });
      };
      render();
    },
    async heat(box) {
      const rows = await get('signals/flows.json');
      let kind = params().get('rows') === 'bucket' ? 'bucket' : 'theme';
      box.innerHTML = '<p class="lede">Money moving into and out of the funds each day, as a share of each group\'s size. ' +
        '<span style="color:rgb(23,87,172);font-weight:600">Blue</span> is money in, <span style="color:rgb(192,57,43);font-weight:600">red</span> is money out. ' +
        'Rows are sorted by the last 20 days. A column of one color is the whole market moving; a single row lighting up is a theme getting attention.</p>' +
        '<div class="controls"><span id="kctl"></span></div><div class="viz" id="hm"></div><div class="scale-legend" id="hl"></div>';
      const ctl = document.createElement('span'); ctl.className = 'periods';
      [['theme', 'By theme'], ['bucket', 'By bucket']].forEach(([k, label]) => {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', k === kind);
        b.onclick = () => { kind = k; ctl.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); setParams({view: 'heat', rows: k === 'bucket' ? 'bucket' : ''}); render(); };
        ctl.appendChild(b);
      });
      box.querySelector('#kctl').appendChild(ctl);
      const el = box.querySelector('#hm');
      const render = () => {
        const rs = rows.filter((r) => r.kind === kind && r.assets > 0).sort((a, b) => (b.flow_20d_pct || 0) - (a.flow_20d_pct || 0));
        const dates = (rs[0] || {daily: []}).daily.map((d) => d[0]);
        if (dates.length < 2) { el.innerHTML = '<p class="empty">The heat map needs two days of shares outstanding.</p>'; return; }
        const vals = rs.flatMap((r) => r.daily.map((d) => d[1] / r.assets * 100));
        const sorted = vals.map(Math.abs).sort((a, b) => a - b);
        const cap = Math.max(0.05, sorted[Math.floor(sorted.length * 0.95)] || 0.05);
        const W = Math.max(320, el.clientWidth), lw = W < 560 ? 112 : 230, cw = Math.max(4, (W - lw - 8) / dates.length), ch = 26;
        const H = rs.length * ch + 30;
        let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="Heat map of money flows">';
        rs.forEach((r, i) => {
          svg += '<text class="tick" x="' + (lw - 8) + '" y="' + (i * ch + 17) + '" text-anchor="end">' + esc(W < 560 && r.name.length > 16 ? r.name.slice(0, 15) + '…' : r.name) + '</text>';
          r.daily.forEach(([d, v], j) => {
            const pctv = v / r.assets * 100;
            svg += '<rect class="hm-cell" data-r="' + i + '" data-j="' + j + '" x="' + (lw + j * cw) + '" y="' + (i * ch + 2) + '" width="' + Math.max(1, cw - 2) + '" height="' + (ch - 4) + '" rx="2" fill="' + diverge(pctv / cap) + '"/>';
          });
        });
        const every = Math.max(1, Math.ceil(dates.length / Math.floor((W - lw) / 70)));
        dates.forEach((d, j) => { if (j % every === 0) svg += '<text class="tick" x="' + (lw + j * cw) + '" y="' + (H - 8) + '">' + esc(shortDay(d)) + '</text>'; });
        svg += '</svg>';
        el.innerHTML = '<div class="chart-wrap">' + svg + '</div>';
        box.querySelector('#hl').innerHTML = '<span>Out ' + cap.toFixed(2) + '%+</span><i style="background:linear-gradient(90deg,' + diverge(-1) + ',' + diverge(0) + ',' + diverge(1) + ')"></i><span>In ' + cap.toFixed(2) + '%+ of the group\'s size, per day</span>';
        const cwr = el.querySelector('.chart-wrap'), tip = tipBox(cwr);
        cwr.querySelectorAll('.hm-cell').forEach((c) => {
          const r = rs[+c.dataset.r], [d, v] = r.daily[+c.dataset.j];
          c.addEventListener('pointermove', (e) => tip.show(e, '<div class="tip-date">' + esc(r.name) + ', ' + esc(day(d)) + '</div><div>' + money(v) + ' (' + signed(v / r.assets * 100, 2) + ')</div>'));
          c.addEventListener('pointerleave', () => tip.hide());
        });
      };
      render();
    },
    async similar(box) {
      const s = await get('signals/similarity.json');
      box.innerHTML = '<p class="lede">How much two fund companies own the same things: the share of their money (all their funds added up) that sits in the same stocks. ' +
        'Darker blue is more alike. Companies are in bucket order, so a dark block shows a group that thinks alike, and a Scout that looks like the Confirmers isn\'t scouting much.</p><div class="viz" id="sg"></div>' +
        '<div class="scale-legend"><span>0%</span><i style="background:linear-gradient(90deg,' + SEQ.join(',') + ')"></i><span id="smax"></span></div>';
      const el = box.querySelector('#sg');
      const n = s.companies.length, max = Math.max(...s.overlap.flat().filter((v) => v != null));
      box.querySelector('#smax').textContent = max.toFixed(0) + '% the same';
      const W = Math.min(Math.max(320, el.clientWidth), 820), lw = W < 560 ? 96 : 150;
      const c = Math.floor((W - lw - 4) / n), H = lw + c * n + 4;
      let svg = '<svg class="chart" width="' + (lw + c * n + 4) + '" height="' + H + '" role="img" aria-label="Grid of how alike the fund companies are">';
      const short = (x) => W < 560 && x.length > 11 ? x.slice(0, 10) + '…' : x;
      s.companies.forEach((name, i) => {
        svg += '<rect x="' + (lw - 12) + '" y="' + (lw + i * c + c / 2 - 4) + '" width="8" height="8" rx="2" class="bkfill b-' + s.buckets[i] + '"/>';
        svg += '<text class="tick" x="' + (lw - 16) + '" y="' + (lw + i * c + c / 2 + 4) + '" text-anchor="end">' + esc(short(name)) + '</text>';
        svg += '<text class="tick" transform="translate(' + (lw + i * c + c / 2 + 4) + ',' + (lw - 8) + ') rotate(-60)">' + esc(short(name)) + '</text>';
        s.overlap[i].forEach((v, j) => {
          svg += '<rect class="sg-cell" data-i="' + i + '" data-j="' + j + '" x="' + (lw + j * c) + '" y="' + (lw + i * c) + '" width="' + (c - 2) + '" height="' + (c - 2) + '" rx="2" fill="' + (v == null ? '#fff' : seq(v / max * 0.999)) + '"' + (v == null ? ' stroke="var(--rule)"' : '') + '/>';
        });
      });
      svg += '</svg>';
      el.innerHTML = '<div class="chart-wrap" style="display:inline-block">' + svg + '</div>';
      const cw = el.querySelector('.chart-wrap'), tip = tipBox(cw);
      cw.querySelectorAll('.sg-cell').forEach((r) => {
        const i = +r.dataset.i, j = +r.dataset.j, v = s.overlap[i][j];
        if (v == null) return;
        r.addEventListener('pointermove', (e) => tip.show(e, '<div class="tip-date">' + esc(s.companies[i]) + ' and ' + esc(s.companies[j]) + '</div><div><b>' + v.toFixed(0) + '%</b> of their money is in the same stocks</div>'));
        r.addEventListener('pointerleave', () => tip.hide());
      });
    },
    async network(box) {
      const raw = await get('signals/network.json');
      // Stocks with no strong link to any other are left out, so they don't float in the corners.
      const linked = new Set(raw.edges.flatMap((e) => [e[0], e[1]]));
      const net = {nodes: raw.nodes.filter((n) => linked.has(n.id)), edges: raw.edges};
      const tcount = {}; net.nodes.forEach((n) => { tcount[n.theme] = (tcount[n.theme] || 0) + 1; });
      const themes = Object.keys(tcount).filter((t) => tcount[t] >= 2).sort();
      let pick = params().get('theme') || '';
      box.innerHTML = '<p class="lede">The ' + net.nodes.length + ' stocks held by the most Scout, Picker and Hybrid companies. A line joins two stocks when mostly the same companies own both, ' +
        'so stocks that travel together cluster together. Bigger dots are held by more companies. Pick a theme to light it up.</p>' +
        '<div class="controls"><select id="th" aria-label="Theme"><option value="">Light up a theme</option>' + themes.map((t) => '<option>' + esc(t) + '</option>').join('') + '</select></div><div class="viz" id="nw"></div>';
      const sel = box.querySelector('#th'); sel.value = pick;
      const el = box.querySelector('#nw');
      const W = Math.max(320, el.clientWidth), H = Math.round(Math.max(420, Math.min(720, W * 0.7)));
      // Force layout (Fruchterman-Reingold): linked dots pull together, all dots push apart,
      // and moves shrink step by step. Same start every time, so the picture is stable.
      let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      const idx = Object.fromEntries(net.nodes.map((n, i) => [n.id, i]));
      const P = net.nodes.map(() => ({x: W / 2 + (rnd() - 0.5) * W * 0.9, y: H / 2 + (rnd() - 0.5) * H * 0.9}));
      const E = net.edges.filter((e) => e[0] in idx && e[1] in idx).map((e) => [idx[e[0]], idx[e[1]], e[2], e[3] || 0.6]);
      const k = 0.55 * Math.sqrt((W * H) / net.nodes.length);
      const ITER = 400;
      for (let it = 0; it < ITER; it++) {
        const temp = (W / 8) * (1 - it / ITER) + 0.5;
        const D = P.map(() => ({x: 0, y: 0}));
        for (let a = 0; a < P.length; a++) for (let b = a + 1; b < P.length; b++) {
          const dx = P[a].x - P[b].x, dy = P[a].y - P[b].y, d = Math.sqrt(dx * dx + dy * dy) + 0.01, f = (k * k) / d / d;
          D[a].x += dx * f; D[a].y += dy * f; D[b].x -= dx * f; D[b].y -= dy * f;
        }
        E.forEach(([a, b, , sc]) => {
          const dx = P[a].x - P[b].x, dy = P[a].y - P[b].y, d = Math.sqrt(dx * dx + dy * dy) + 0.01, f = d / k * sc * 2.2;
          D[a].x -= dx * f; D[a].y -= dy * f; D[b].x += dx * f; D[b].y += dy * f;
        });
        P.forEach((p, i) => {
          D[i].x += (W / 2 - p.x) * 0.08; D[i].y += (H / 2 - p.y) * 0.11;
          const l = Math.sqrt(D[i].x * D[i].x + D[i].y * D[i].y) + 0.01, m = Math.min(l, temp);
          p.x = Math.max(14, Math.min(W - 14, p.x + D[i].x / l * m));
          p.y = Math.max(14, Math.min(H - 14, p.y + D[i].y / l * m));
        });
      }
      const maxLead = Math.max(...net.nodes.map((n) => n.lead));
      const rad = (n) => 3 + 7 * Math.sqrt(n.lead / maxLead);
      const labelled = new Set(net.nodes.slice().sort((a, b) => b.lead - a.lead).slice(0, W < 560 ? 12 : 30).map((n) => n.id));
      const render = () => {
        setParams({view: 'network', theme: pick});
        const on = (n) => !pick || n.theme === pick;
        let svg = '<svg class="chart" width="' + W + '" height="' + H + '" role="img" aria-label="Network of stocks held by the same companies">';
        E.forEach(([a, b]) => {
          const lit = pick && on(net.nodes[a]) && on(net.nodes[b]);
          svg += '<line x1="' + P[a].x.toFixed(1) + '" y1="' + P[a].y.toFixed(1) + '" x2="' + P[b].x.toFixed(1) + '" y2="' + P[b].y.toFixed(1) + '" stroke="' + (lit ? '#84b9f3' : '#dfe3e8') + '" stroke-width="1"/>';
        });
        net.nodes.forEach((n, i) => {
          const lit = on(n);
          svg += '<circle class="nw-node" data-i="' + i + '" cx="' + P[i].x.toFixed(1) + '" cy="' + P[i].y.toFixed(1) + '" r="' + rad(n).toFixed(1) + '" fill="' + (pick ? (lit ? '#257de0' : '#cfd5dc') : '#5d6878') + '" stroke="#fff" stroke-width="2"/>';
        });
        const placed = [];
        net.nodes.map((n, i) => i).sort((a, b) => net.nodes[b].lead - net.nodes[a].lead).forEach((i) => {
          const n = net.nodes[i];
          if (!((labelled.has(n.id) && !pick) || (pick && on(n)))) return;
          const t = tk(n.ticker) || n.name.slice(0, 12), bx = P[i].x + rad(n) + 3, by = P[i].y - 6, bw = t.length * 6.6, bh = 12;
          if (placed.some((q) => bx < q.x + q.w && bx + bw > q.x && by < q.y + q.h && by + bh > q.y) || bx + bw > W) return;
          placed.push({x: bx, y: by, w: bw, h: bh});
          svg += '<text class="nw-label" x="' + bx.toFixed(1) + '" y="' + (P[i].y + 4).toFixed(1) + '">' + esc(t) + '</text>';
        });
        svg += '</svg>';
        el.innerHTML = '<div class="chart-wrap">' + svg + '</div>';
        const cw = el.querySelector('.chart-wrap'), tip = tipBox(cw);
        cw.querySelectorAll('.nw-node').forEach((c) => {
          const n = net.nodes[+c.dataset.i];
          const links = E.filter((e) => e[0] === +c.dataset.i || e[1] === +c.dataset.i).map((e) => net.nodes[e[0] === +c.dataset.i ? e[1] : e[0]]);
          c.addEventListener('pointermove', (e) => tip.show(e, '<div class="tip-date">' + esc(tk(n.ticker)) + ' ' + esc(n.name) + '</div><div>' + esc(n.theme) + '</div><div>' +
            plural(n.lead, 'Scout, Picker or Hybrid company', 'Scout, Picker or Hybrid companies') + '</div>' + (links.length ? '<div>Linked to ' + links.slice(0, 6).map((l) => esc(tk(l.ticker))).join(', ') + '</div>' : '')));
          c.addEventListener('pointerleave', () => tip.hide());
          c.addEventListener('click', () => { location.hash = stockHref(n.id); });
        });
      };
      sel.onchange = () => { pick = sel.value; render(); };
      render();
    },
  };

  /* ---------- How it works ---------- */
  async function about() {
    const summary = await get('summary.json');
    const r = summary.rules;
    page('<h1>How this works</h1><div class="prose">' +
      '<p>Many fund companies post every holding of their ETFs on their websites each day. This site collects those files for ' + summary.funds +
      ' AI and theme ETFs from ' + summary.companies.length + ' fund companies every day and compares each trading day with the one before. No AI is used anywhere in the daily process: it is plain scripts and simple math.</p>' +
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
    const name = parts[0] || 'home', arg = decodeURIComponent(parts.slice(1).join('/'));
    const nav = {home: 'home', rank: 'rank', paper: 'paper', build: 'build', combos: 'combos', trends: 'trends', account: 'account', overview: 'today', today: 'today', overlap: 'overlap', changes: 'changes', signals: 'signals', maps: 'maps', stocks: 'stocks', stock: 'stocks', funds: 'funds', fund: 'funds', compare: 'compare', about: 'about'}[name] || 'home';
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
      else if (name === 'maps') await maps();
      else if (name === 'overlap') await overlap();
      else if (name === 'rank') await rank();
      else if (name === 'account') await votesPage();
      else if (name === 'paper') { await paperPage(); await pausedNote('signals', 'No new signals are logged. Ones already open are still scored.'); }
      else if (name === 'build') await buildPage();
      else if (name === 'combos') { await combosPage(); await pausedNote('combos', 'No new pretend buys. Ones already open still finish and are scored.'); }
      else if (name === 'trends') await trendsPage();
      else if (name === 'overview' || name === 'today') await today();
      else await home();
    } catch (e) {
      page('<h1>The data did not load</h1><p class="empty">' + esc(e.message) + '. Reload the page; if it keeps happening, the last daily run may still be saving.</p>');
    }
  }
  get('summary.json').then((s) => {
    document.getElementById('asof').textContent = 'Holdings through ' + day(s.latest_date) + ', ' + s.funds + ' funds';
  }).catch(() => {});
  window.addEventListener('hashchange', route);
  setupSearch();
  route();
})();
