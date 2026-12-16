// Run on any www.nb.com page. Builds window.__inbox = {FUND: [lines]}.
// Reads each fund's holdings .xlsx inside the page (nothing is downloaded).
await (async () => {
  const FUNDS = {NBDS: '3632', NBET: '3634'};
  const COLS = ['Ticker', 'ISIN', 'Security description', 'Industry(Sector)', 'Market Value', 'Weight', 'Number of Shares',
                'Price', 'Location', 'Currency'];
  const clean = v => (v === null || v === undefined) ? '' : String(v).replace(/[|\r\n]+/g, ' ').trim();
  const unzip = async buf => {
    const dv = new DataView(buf), u8 = new Uint8Array(buf), files = {};
    let eocd = u8.length - 22; while (eocd > 0 && dv.getUint32(eocd, true) !== 0x06054b50) eocd--;
    let p = dv.getUint32(eocd + 16, true); const n = dv.getUint16(eocd + 10, true);
    for (let i = 0; i < n; i++) {
      const method = dv.getUint16(p + 10, true), csize = dv.getUint32(p + 20, true), nlen = dv.getUint16(p + 28, true),
            elen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true), off = dv.getUint32(p + 42, true);
      const name = new TextDecoder().decode(u8.slice(p + 46, p + 46 + nlen));
      const lnl = dv.getUint16(off + 26, true), lel = dv.getUint16(off + 28, true);
      const data = u8.slice(off + 30 + lnl + lel, off + 30 + lnl + lel + csize);
      let out = data;
      if (method === 8) out = new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
      if (/\.xml$/.test(name)) files[name] = new TextDecoder().decode(out);
      p += 46 + nlen + elen + clen;
    }
    return files;
  };
  const sheet = async url => {
    const buf = await (await fetch(url, {cache: 'no-store'})).arrayBuffer();
    if (new Uint8Array(buf)[0] !== 0x50) throw new Error('not an Excel file');
    const f = await unzip(buf), P = new DOMParser();
    const ssKey = Object.keys(f).find(k => /sharedStrings\.xml$/i.test(k));
    const ss = ssKey ? [...P.parseFromString(f[ssKey], 'text/xml').getElementsByTagNameNS('*', 'si')].map(x => x.textContent) : [];
    const key = Object.keys(f).filter(k => /worksheets\/sheet\d*\.xml$/i.test(k)).sort()[0];
    const doc = P.parseFromString(f[key], 'text/xml');
    const colIndex = ref => [...ref.replace(/\d+/g, '')].reduce((a, ch) => a * 26 + ch.charCodeAt(0) - 64, 0) - 1;
    return [...doc.getElementsByTagNameNS('*', 'row')].map(row => {
      const out = [];
      for (const c of row.getElementsByTagNameNS('*', 'c')) {
        const v = c.getElementsByTagNameNS('*', 'v')[0]?.textContent ?? c.textContent;
        out[colIndex(c.getAttribute('r') || 'A1')] = c.getAttribute('t') === 's' ? ss[+v] : v;
      }
      return Array.from(out, x => x ?? '');
    });
  };
  window.__inbox = {};
  const summary = {};
  for (const [fund, code] of Object.entries(FUNDS)) {
    try {
      const rows = await sheet('/api/marketing/downloadetfdetailedholdingsxls?compositecode=' + code);
      const val = label => { const r = rows.find(r => (r[0] || '').trim().toUpperCase() === label); return r ? clean(r[1]) : ''; };
      const label = val('AS OF');
      const facts = ['so=' + val('SHARES OUTSTANDING').replace(/,/g, ''), 'nav=' + val('NET ASSET VALUE').replace(/[$,]/g, ''),
                     'tna_text=' + val('TOTAL NET ASSETS')];
      const hi = rows.findIndex(r => r[0] === 'Ticker');
      const lines = rows.slice(hi + 1).filter(r => r.length >= COLS.length && r[2]).map(r => r.slice(0, COLS.length).map(clean).join('|'));
      window.__inbox[fund] = ['#company Neuberger Berman', '#fund ' + fund, '#label ' + label, '#facts ' + facts.join('|'),
        '#cols ' + COLS.join('|'), '#count ' + lines.length, ...lines];
      summary[fund] = label + ', ' + lines.length + ' lines, ' + facts.join(' ');
    } catch (e) { summary[fund] = 'FAILED: ' + e; }
  }
  return summary;
})()
