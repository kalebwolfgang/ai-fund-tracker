// Run on any www.invesco.com page. Builds window.__inbox = {FUND: [lines]}.
await (async () => {
  const FUNDS = {PSI: '46137V647', SOXQ: '46138G615', IGPT: '46137V639', KNCT: '46137V688', CQQQ: '46138E800', PTF: '46137V811',
                 QQQJ: '46138G631', QQQS: '46138G482', PPA: '46137V100', PSCT: '46138E115', QQI: '46138G367'};
  const COLS = ['ticker', 'issuerName', 'units', 'percentageOfTotalNetAssets', 'securityTypeName', 'securityTypeCode',
                'marketValueBase', 'cusip', 'localCurrencyName'];
  const B = 'https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/';
  const clean = v => (v === null || v === undefined) ? '' : String(v).replace(/[|\r\n]+/g, ' ').trim();
  const get = async url => (await fetch(url, {headers: {Accept: 'application/json'}, cache: 'no-store'})).json();
  window.__inbox = {};
  const summary = {};
  for (const [fund, cusip] of Object.entries(FUNDS)) {
    try {
      const h = await get(B + cusip + '/holdings/fund?idType=cusip&productType=ETF');
      const p = await get(B + cusip + '/prices?idType=cusip&productType=ETF&variationType=priceListing');
      const facts = ['effectiveDate', 'nav', 'marketValue', 'sharesOutstanding'].map(k => k + '=' + clean(p[k]));
      const rows = h.holdings.map(x => COLS.map(c => clean(x[c])).join('|'));
      window.__inbox[fund] = ['#company Invesco', '#fund ' + fund, '#label ' + h.effectiveDate, '#facts ' + facts.join('|'),
        '#cols ' + COLS.join('|'), '#count ' + rows.length, ...rows];
      summary[fund] = h.effectiveDate + ', ' + rows.length + ' lines, ' + facts.join(' ');
    } catch (e) { summary[fund] = 'FAILED: ' + e; }
  }
  return summary;
})()
