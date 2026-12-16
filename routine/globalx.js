// Run on any www.globalxetfs.com page. Builds window.__inbox = {FUND: [lines]}.
await (async () => {
  const FUNDS = ['AIQ','BOTZ','CHPX','BUG','DTCR','ZAP','SHLD','ORBX','MLCC','CCHP','ACHP','LLMA','SMRZ','URA','PAVE','CLOU','DRIV','SNSR'];
  const COLS = ['ticker', 'name', 'sedol', 'shares', 'marketValue', 'netAssets', 'securityType'];
  const clean = v => (v === null || v === undefined) ? '' : String(v).replace(/[|\r\n]+/g, ' ').trim();
  const text = html => html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ')
    .replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
  const arrayAt = (s, i) => {   // the JSON array that starts at s[i] ("[")
    let depth = 0, inStr = false;
    for (let j = i; j < s.length; j++) {
      const ch = s[j];
      if (inStr) { if (ch === '\\') j++; else if (ch === '"') inStr = false; continue; }
      if (ch === '"') inStr = true; else if (ch === '[' || ch === '{') depth++;
      else if (ch === ']' || ch === '}') { depth--; if (depth === 0) return JSON.parse(s.slice(i, j + 1)); }
    }
    throw new Error('holdings list not closed');
  };
  window.__inbox = {};
  const summary = {};
  for (const fund of FUNDS) {
    try {
      const raw = await (await fetch('/funds/' + fund.toLowerCase() + '/', {cache: 'no-store'})).text();
      if (/Security Checkpoint/.test(raw.slice(0, 3000))) throw new Error('bot check page');
      const data = [...raw.matchAll(/self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)/g)].map(m => JSON.parse(m[1])).join('');
      const start = data.indexOf('"holdings":[');
      if (start < 0) throw new Error('holdings list not found');
      const holdings = arrayAt(data, start + '"holdings":'.length);
      const dates = [...data.slice(0, start).matchAll(/"asOfDate":"([A-Z][a-z]{2} \d{1,2}, \d{4})"/g)].map(m => m[1]);
      const label = dates.pop();
      const facts = [];
      let m = data.match(/"label":"NAV","value":"\$*([\d.,]+)"[^}]*?"asOfDate":"([^"]+)"/);
      if (m) facts.push('nav=' + m[1].replace(/,/g, ''), 'nav_label=' + m[2]);
      m = text(raw).match(/Fund Details As of ([A-Z][a-z]{2} \d{1,2}, \d{4}).{0,400}?Shares Outstanding ([\d,]+)/);
      if (m) facts.push('so_label=' + m[1], 'so=' + m[2].replace(/,/g, ''));
      const rows = holdings.map(h => COLS.map(c => clean(h[c])).join('|'));
      window.__inbox[fund] = ['#company Global X', '#fund ' + fund, '#label ' + label, '#facts ' + facts.join('|'),
        '#cols ' + COLS.join('|'), '#count ' + rows.length, ...rows];
      summary[fund] = label + ', ' + rows.length + ' lines, ' + (facts.length ? facts.join(' ') : 'NO FACTS');
    } catch (e) { summary[fund] = 'FAILED: ' + e; }
    await new Promise(r => setTimeout(r, 1500));   // gentle, visitor-like pace
  }
  return summary;
})()
