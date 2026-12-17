/* Daily holdings collector for the four companies that block scripts.
   Loaded by a short bookmark (see BROWSER_ROUTINE.md). Click it on a
   WisdomTree, Global X, Invesco or Neuberger Berman page: it reads that
   company's funds inside the page and keeps them in the tab (window.name,
   which stays with the tab when it moves to the next site). A "Next" button
   opens the next company's site in the same tab; click the bookmark there
   again. After the last company, "Save file" saves one text file with all
   four companies to Downloads. Clicked on any other page, it offers to
   start at WisdomTree. File format: see collector/readers/inbox.py.
   A copy of this file is in extension/collect.js: keep the two the same. */
(function () {
  'use strict';
  var clean = function (v) { return (v === null || v === undefined) ? '' : String(v).replace(/[|\r\n]+/g, ' ').trim(); };
  var text = function (html) {
    return html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ')
      .replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
  };
  var block = function (company, fund, label, facts, cols, rows) {
    return ['#company ' + company, '#fund ' + fund, '#label ' + label, '#facts ' + facts.join('|'),
            '#cols ' + cols.join('|'), '#count ' + rows.length].concat(rows).join('\n');
  };
  var sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  var old = document.getElementById('aft-box');
  if (old) old.remove();
  var box = document.createElement('div');
  box.id = 'aft-box';
  box.style.cssText = 'position:fixed;top:16px;right:16px;z-index:2147483647;background:#fff;color:#111;border:2px solid #1a73e8;' +
    'border-radius:8px;padding:14px 16px;font:15px/1.4 Arial,sans-serif;box-shadow:0 4px 16px rgba(0,0,0,.25);max-width:340px';
  var say = function (msg) { box.textContent = msg; };
  if (!window.__aftJobsOnly) document.body.appendChild(box);

  /* ---------- WisdomTree ---------- */
  async function wisdomtree(progress) {
    var FUNDS = {WTAI: 30084865, WCBR: 21564243, WCLD: 3813179, WQTM: 58730141, WDRN: 58730420, WSPC: 58730496, WDNA: 24891703};
    var COLS = ['dt', 'assetGroup', 'securityTicker', 'securityName', 'shares', 'marketValueBase', 'wgt', 'figi'];
    var out = [], bad = [], n = 0, names = Object.keys(FUNDS);
    for (var fund of names) {
      progress(fund, ++n, names.length);
      try {
        var page = text(await (await fetch('/us/products/megatrends/' + fund.toLowerCase(), {cache: 'no-store'})).text());
        var facts = [];
        var m = page.match(/Product Overview As of (\d\d?\/\d\d?\/\d{4}).{0,300}?Total Assets \(000\) \$([\d,.]+) Shares Outstanding ([\d,]+)/);
        if (m) facts.push('facts_label=' + m[1], 'assets000=' + m[2].replace(/,/g, ''), 'so=' + m[3].replace(/,/g, ''));
        m = page.match(/As of (\d\d?\/\d\d?\/\d{4}) NAV \$([\d,.]+)/);
        if (m) facts.push('nav_label=' + m[1], 'nav=' + m[2].replace(/,/g, ''));
        var feed = await (await fetch('/api/fund-holdings/' + FUNDS[fund], {cache: 'no-store'})).json();
        var label = feed.map(function (r) { return (r.dt || '').slice(0, 10); }).sort().pop();
        var rows = feed.filter(function (r) { return (r.dt || '').slice(0, 10) === label; }).map(function (r) {
          return COLS.map(function (c) { return clean(c === 'dt' ? (r.dt || '').slice(0, 10) : r[c]); }).join('|');
        });
        if (!rows.length) throw new Error('empty');
        out.push(block('WisdomTree', fund, label, facts, COLS, rows));
      } catch (e) { bad.push(fund); }
    }
    return {company: 'WisdomTree', total: names.length, out: out, bad: bad};
  }

  /* ---------- Global X ---------- */
  function arrayAt(s, i) {
    var depth = 0, inStr = false;
    for (var j = i; j < s.length; j++) {
      var ch = s[j];
      if (inStr) { if (ch === '\\') j++; else if (ch === '"') inStr = false; continue; }
      if (ch === '"') inStr = true;
      else if (ch === '[' || ch === '{') depth++;
      else if (ch === ']' || ch === '}') { depth--; if (depth === 0) return JSON.parse(s.slice(i, j + 1)); }
    }
    throw new Error('holdings list not closed');
  }
  async function globalx(progress) {
    var FUNDS = ['AIQ', 'BOTZ', 'CHPX', 'BUG', 'DTCR', 'ZAP', 'SHLD', 'ORBX', 'MLCC', 'CCHP', 'ACHP', 'LLMA', 'SMRZ', 'URA', 'PAVE', 'CLOU', 'DRIV', 'SNSR'];
    var COLS = ['ticker', 'name', 'sedol', 'shares', 'marketValue', 'netAssets', 'securityType'];
    var out = [], bad = [], n = 0;
    for (var fund of FUNDS) {
      progress(fund, ++n, FUNDS.length);
      try {
        var raw = await (await fetch('/funds/' + fund.toLowerCase() + '/', {cache: 'no-store'})).text();
        if (/Security Checkpoint/.test(raw.slice(0, 3000))) throw new Error('bot check');
        var data = Array.from(raw.matchAll(/self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)/g)).map(function (m) { return JSON.parse(m[1]); }).join('');
        var start = data.indexOf('"holdings":[');
        if (start < 0) throw new Error('no holdings');
        var holdings = arrayAt(data, start + '"holdings":'.length);
        var dates = Array.from(data.slice(0, start).matchAll(/"asOfDate":"([A-Z][a-z]{2} \d{1,2}, \d{4})"/g)).map(function (m) { return m[1]; });
        var label = dates.pop();
        var facts = [];
        var m = data.match(/"label":"NAV","value":"\$*([\d.,]+)"[^}]*?"asOfDate":"([^"]+)"/);
        if (m) facts.push('nav=' + m[1].replace(/,/g, ''), 'nav_label=' + m[2]);
        m = text(raw).match(/Fund Details As of ([A-Z][a-z]{2} \d{1,2}, \d{4}).{0,400}?Shares Outstanding ([\d,]+)/);
        if (m) facts.push('so_label=' + m[1], 'so=' + m[2].replace(/,/g, ''));
        var rows = holdings.map(function (h) { return COLS.map(function (c) { return clean(h[c]); }).join('|'); });
        out.push(block('Global X', fund, label, facts, COLS, rows));
      } catch (e) { bad.push(fund); }
      await sleep(1000);
    }
    return {company: 'Global X', total: FUNDS.length, out: out, bad: bad};
  }

  /* ---------- Invesco ---------- */
  async function invesco(progress) {
    var FUNDS = {PSI: '46137V647', SOXQ: '46138G615', IGPT: '46137V639', KNCT: '46137V688', CQQQ: '46138E800', PTF: '46137V811',
                 QQQJ: '46138G631', QQQS: '46138G482', PPA: '46137V100', PSCT: '46138E115', QQI: '46138G367'};
    var COLS = ['ticker', 'issuerName', 'units', 'percentageOfTotalNetAssets', 'securityTypeName', 'securityTypeCode',
                'marketValueBase', 'cusip', 'localCurrencyName'];
    var B = 'https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/';
    var get = async function (url) { return (await fetch(url, {headers: {Accept: 'application/json'}, cache: 'no-store'})).json(); };
    var out = [], bad = [], n = 0, names = Object.keys(FUNDS);
    for (var fund of names) {
      progress(fund, ++n, names.length);
      for (var attempt = 0; attempt < 2; attempt++) {
        try {
          var h = await get(B + FUNDS[fund] + '/holdings/fund?idType=cusip&productType=ETF');
          var p = await get(B + FUNDS[fund] + '/prices?idType=cusip&productType=ETF&variationType=priceListing');
          var facts = ['effectiveDate', 'nav', 'marketValue', 'sharesOutstanding'].map(function (k) { return k + '=' + clean(p[k]); });
          var rows = h.holdings.map(function (x) { return COLS.map(function (c) { return clean(x[c]); }).join('|'); });
          out.push(block('Invesco', fund, h.effectiveDate, facts, COLS, rows));
          break;
        } catch (e) { if (attempt === 1) bad.push(fund); else await sleep(1500); }
      }
    }
    // QQQ is only a comparison line on the website: its daily price (NAV), no holdings.
    try {
      var q = await get(B + '46090E103/prices?idType=cusip&productType=ETF&variationType=priceListing');
      if (q.nav) out.push(block('Invesco', 'QQQ', q.effectiveDate, ['effectiveDate=' + clean(q.effectiveDate), 'nav=' + clean(q.nav)], ['none'], []));
    } catch (e) { /* the comparison line just skips a day */ }
    return {company: 'Invesco', total: names.length, out: out, bad: bad};
  }

  /* ---------- Neuberger Berman ---------- */
  async function unzip(buf) {
    var dv = new DataView(buf), u8 = new Uint8Array(buf), files = {};
    var eocd = u8.length - 22;
    while (eocd > 0 && dv.getUint32(eocd, true) !== 0x06054b50) eocd--;
    var p = dv.getUint32(eocd + 16, true), n = dv.getUint16(eocd + 10, true);
    for (var i = 0; i < n; i++) {
      var method = dv.getUint16(p + 10, true), csize = dv.getUint32(p + 20, true), nlen = dv.getUint16(p + 28, true),
          elen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true), off = dv.getUint32(p + 42, true);
      var name = new TextDecoder().decode(u8.slice(p + 46, p + 46 + nlen));
      var lnl = dv.getUint16(off + 26, true), lel = dv.getUint16(off + 28, true);
      var data = u8.slice(off + 30 + lnl + lel, off + 30 + lnl + lel + csize), out = data;
      if (method === 8) out = new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
      if (/\.xml$/.test(name)) files[name] = new TextDecoder().decode(out);
      p += 46 + nlen + elen + clen;
    }
    return files;
  }
  async function sheet(url) {
    var buf = await (await fetch(url, {cache: 'no-store'})).arrayBuffer();
    if (new Uint8Array(buf)[0] !== 0x50) throw new Error('not an Excel file');
    var f = await unzip(buf), P = new DOMParser();
    var ssKey = Object.keys(f).find(function (k) { return /sharedStrings\.xml$/i.test(k); });
    var ss = ssKey ? Array.from(P.parseFromString(f[ssKey], 'text/xml').getElementsByTagNameNS('*', 'si')).map(function (x) { return x.textContent; }) : [];
    var key = Object.keys(f).filter(function (k) { return /worksheets\/sheet\d*\.xml$/i.test(k); }).sort()[0];
    var doc = P.parseFromString(f[key], 'text/xml');
    var colIndex = function (ref) { return Array.from(ref.replace(/\d+/g, '')).reduce(function (a, ch) { return a * 26 + ch.charCodeAt(0) - 64; }, 0) - 1; };
    return Array.from(doc.getElementsByTagNameNS('*', 'row')).map(function (row) {
      var o = [];
      Array.from(row.getElementsByTagNameNS('*', 'c')).forEach(function (c) {
        var v = c.getElementsByTagNameNS('*', 'v')[0] ? c.getElementsByTagNameNS('*', 'v')[0].textContent : c.textContent;
        o[colIndex(c.getAttribute('r') || 'A1')] = c.getAttribute('t') === 's' ? ss[+v] : v;
      });
      return Array.from(o, function (x) { return x === undefined ? '' : x; });
    });
  }
  async function neuberger(progress) {
    var FUNDS = {NBDS: '3632', NBET: '3634'};
    var COLS = ['Ticker', 'ISIN', 'Security description', 'Industry(Sector)', 'Market Value', 'Weight', 'Number of Shares',
                'Price', 'Location', 'Currency'];
    var out = [], bad = [], n = 0, names = Object.keys(FUNDS);
    for (var fund of names) {
      progress(fund, ++n, names.length);
      try {
        var rows = await sheet('/api/marketing/downloadetfdetailedholdingsxls?compositecode=' + FUNDS[fund]);
        var val = function (lab) { var r = rows.find(function (r) { return String(r[0] || '').trim().toUpperCase() === lab; }); return r ? clean(r[1]) : ''; };
        var label = val('AS OF');
        var facts = ['so=' + val('SHARES OUTSTANDING').replace(/,/g, ''), 'nav=' + val('NET ASSET VALUE').replace(/[$,]/g, ''),
                     'tna_text=' + val('TOTAL NET ASSETS')];
        var hi = rows.findIndex(function (r) { return r[0] === 'Ticker'; });
        var lines = rows.slice(hi + 1).filter(function (r) { return r.length >= COLS.length && r[2]; })
          .map(function (r) { return r.slice(0, COLS.length).map(clean).join('|'); });
        if (!label || !lines.length) throw new Error('empty');
        out.push(block('Neuberger Berman', fund, label, facts, COLS, lines));
      } catch (e) { bad.push(fund); }
    }
    return {company: 'Neuberger Berman', total: names.length, out: out, bad: bad};
  }

  /* ---------- run ---------- */
  // The Chrome add-on (extension/) loads this same file with __aftJobsOnly set
  // and calls the readers itself, so the bookmark and the add-on never differ.
  window.__aftJobs = {'WisdomTree': wisdomtree, 'Global X': globalx, 'Invesco': invesco, 'Neuberger Berman': neuberger};
  if (window.__aftJobsOnly) return;
  var STEPS = [
    {company: 'WisdomTree', test: /wisdomtree\.com$/, job: wisdomtree, url: 'https://www.wisdomtree.com/us/products/megatrends/wtai'},
    {company: 'Global X', test: /globalxetfs\.com$/, job: globalx, url: 'https://www.globalxetfs.com/'},
    {company: 'Invesco', test: /invesco\.com$/, job: invesco, url: 'https://www.invesco.com/us/en/financial-products/etfs.html'},
    {company: 'Neuberger Berman', test: /(^|\.)nb\.com$/, job: neuberger, url: 'https://www.nb.com/products/etfs/disrupters-etf'}
  ];
  var today = new Date().toLocaleDateString('en-CA');
  var KEY = 'AFT1:';
  var state = {date: today, done: {}};
  try {
    if (window.name.indexOf(KEY) === 0) {
      var saved = JSON.parse(window.name.slice(KEY.length));
      if (saved.date === today) state = saved;
    }
  } catch (e) { /* start fresh */ }
  var keep = function () { window.name = KEY + JSON.stringify(state); };

  var button = function (label, onclick) {
    var b = document.createElement('button');
    b.textContent = label;
    b.style.cssText = 'display:block;margin-top:10px;padding:8px 14px;font:bold 15px Arial,sans-serif;background:#1a73e8;color:#fff;border:0;border-radius:6px;cursor:pointer';
    b.onclick = onclick;
    box.appendChild(b);
  };
  var summary = function () {
    return STEPS.map(function (st) {
      var d = state.done[st.company];
      return (d ? '\u2713 ' : '\u2022 ') + st.company + ': ' +
        (d ? 'read ' + d.read + ' of ' + d.total + (d.bad.length ? ' (FAILED: ' + d.bad.join(', ') + ')' : '') : 'not yet');
    }).join('\n');
  };
  var save = function () {
    var parts = STEPS.filter(function (st) { return state.done[st.company]; }).map(function (st) { return state.done[st.company].text; });
    var name = 'Fund-holdings-' + today + '.txt';
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([parts.join('\n\n') + '\n'], {type: 'text/plain'}));
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    state = {date: today, done: {}};
    window.name = '';
    say('Saved ' + name + ' to your Downloads. All done for today.');
    setTimeout(function () { box.remove(); }, 8000);
  };
  var show = function () {
    box.style.whiteSpace = 'pre-line';
    var next = STEPS.filter(function (st) { return !state.done[st.company]; })[0];
    say(summary() + (next ? '\n\nNext: click "Go to ' + next.company + '", then click the bookmark again there.' : '\n\nAll 4 done.'));
    if (next) button('Go to ' + next.company, function () { keep(); location.href = next.url; });
    if (Object.keys(state.done).length) button(next ? 'Save what I have now' : 'Save file', save);
    var close = document.createElement('div');
    close.textContent = 'Close';
    close.style.cssText = 'margin-top:10px;color:#1a73e8;cursor:pointer;font-size:13px';
    close.onclick = function () { box.remove(); };
    box.appendChild(close);
  };

  var host = location.hostname;
  var step = STEPS.filter(function (st) { return st.test.test(host); })[0];
  if (!step) { show(); return; }
  say('Reading ' + step.company + '...');
  step.job(function (fund, i, total) { say('Reading ' + step.company + ': ' + fund + ' (' + i + ' of ' + total + ')...'); }).then(function (r) {
    if (r.out.length) {
      state.done[r.company] = {read: r.out.length, total: r.total, bad: r.bad, text: r.out.join('\n\n')};
      keep();
    }
    show();
    if (!r.out.length) box.insertBefore(document.createTextNode(r.company + ': nothing could be read. Try reloading the page and clicking again.\n\n'), box.firstChild);
  }).catch(function (e) { say('Something went wrong: ' + e); });
})();
