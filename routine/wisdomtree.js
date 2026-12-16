// Run on any www.wisdomtree.com page. Builds window.__inbox = {FUND: [lines]}.
await (async () => {
  const FUNDS = {WTAI: 30084865, WCBR: 21564243, WCLD: 3813179, WQTM: 58730141, WDRN: 58730420, WSPC: 58730496, WDNA: 24891703};
  const COLS = ['dt', 'assetGroup', 'securityTicker', 'securityName', 'shares', 'marketValueBase', 'wgt', 'figi'];
  const clean = v => (v === null || v === undefined) ? '' : String(v).replace(/[|\r\n]+/g, ' ').trim();
  const text = html => html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ')
    .replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
  window.__inbox = {};
  const summary = {};
  for (const [fund, id] of Object.entries(FUNDS)) {
    try {
      const page = text(await (await fetch('/us/products/megatrends/' + fund.toLowerCase(), {cache: 'no-store'})).text());
      const facts = [];
      let m = page.match(/Product Overview As of (\d\d?\/\d\d?\/\d{4}).{0,300}?Total Assets \(000\) \$([\d,.]+) Shares Outstanding ([\d,]+)/);
      if (m) facts.push('facts_label=' + m[1], 'assets000=' + m[2].replace(/,/g, ''), 'so=' + m[3].replace(/,/g, ''));
      m = page.match(/As of (\d\d?\/\d\d?\/\d{4}) NAV \$([\d,.]+)/);
      if (m) facts.push('nav_label=' + m[1], 'nav=' + m[2].replace(/,/g, ''));
      const feed = await (await fetch('/api/fund-holdings/' + id, {cache: 'no-store'})).json();
      const label = feed.map(r => (r.dt || '').slice(0, 10)).sort().pop();
      const trim = r => Object.assign({}, r, {dt: (r.dt || '').slice(0, 10)});
      const rows = feed.filter(r => (r.dt || '').slice(0, 10) === label).map(trim).map(r => COLS.map(c => clean(r[c])).join('|'));
      window.__inbox[fund] = ['#company WisdomTree', '#fund ' + fund, '#label ' + label, '#facts ' + facts.join('|'),
        '#cols ' + COLS.join('|'), '#count ' + rows.length, ...rows];
      summary[fund] = label + ', ' + rows.length + ' lines, ' + (facts.length ? facts.join(' ') : 'NO FACTS');
    } catch (e) { summary[fund] = 'FAILED: ' + e; }
  }
  return summary;
})()
