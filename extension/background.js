/* Fund holdings collector (private Chrome add-on, no AI).
   For each of the four companies it opens the company's site in one
   background tab, waits for the page to load like any visit, loads
   collect.js (the same reader code as the bookmark) into the page, and
   collects that company's funds. Then it saves one file,
   Fund-holdings-YYYY-MM-DD.txt, to Downloads.
   If a site shows a bot check that does not clear on its own, that
   company is marked "blocked" and skipped. Nothing tries to get around it. */

const SITES = [
  {company: 'WisdomTree', url: 'https://www.wisdomtree.com/us/products/megatrends/wtai'},
  {company: 'Global X', url: 'https://www.globalxetfs.com/'},
  {company: 'Invesco', url: 'https://www.invesco.com/us/en/financial-products/etfs.html'},
  {company: 'Neuberger Berman', url: 'https://www.nb.com/products/etfs/disrupters-etf'}
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const today = () => new Date().toLocaleDateString('en-CA');

async function setStatus(patch) {
  const {status = {}} = await chrome.storage.local.get('status');
  Object.assign(status, patch);
  await chrome.storage.local.set({status});
}

function waitForLoad(tabId, timeoutMs = 45000) {
  return new Promise((resolve) => {
    const done = () => { chrome.tabs.onUpdated.removeListener(listen); clearTimeout(timer); resolve(); };
    const listen = (id, info) => { if (id === tabId && info.status === 'complete') done(); };
    const timer = setTimeout(done, timeoutMs);
    chrome.tabs.onUpdated.addListener(listen);
  });
}

async function pageTitle(tabId) {
  const [r] = await chrome.scripting.executeScript({target: {tabId}, func: () => document.title});
  return (r && r.result) || '';
}

// A bot-check page ("Vercel Security Checkpoint", Cloudflare "Just a moment...")
// usually clears by itself in a real browser. Wait up to 30 seconds; if it is
// still there, give up on that company.
async function pageReady(tabId) {
  for (let i = 0; i < 15; i++) {
    const t = await pageTitle(tabId).catch(() => '');
    if (!/security checkpoint|just a moment|attention required|access denied/i.test(t)) return true;
    await sleep(2000);
  }
  return false;
}

async function readCompany(tabId, site) {
  await chrome.tabs.update(tabId, {url: site.url});
  await sleep(500);
  await waitForLoad(tabId);
  if (!(await pageReady(tabId))) return {company: site.company, blocked: true, total: 0, out: [], bad: []};
  await sleep(1500);
  await chrome.scripting.executeScript({target: {tabId}, world: 'MAIN', func: () => { window.__aftJobsOnly = true; }});
  await chrome.scripting.executeScript({target: {tabId}, world: 'MAIN', files: ['collect.js']});
  const [r] = await chrome.scripting.executeScript({
    target: {tabId}, world: 'MAIN',
    func: async (company) => {
      const res = await window.__aftJobs[company](() => {});
      return {company: res.company, total: res.total, out: res.out, bad: res.bad};
    },
    args: [site.company]
  });
  return r.result;
}

let running = false;

async function collect() {
  if (running) return;
  running = true;
  const results = {};
  await chrome.storage.local.set({status: {state: 'running', started: new Date().toLocaleString(), heartbeat: Date.now(), companies: {}}});
  // Chrome puts an add-on to sleep after about 30 quiet seconds, even in the
  // middle of a long page read (Invesco takes a while). Touching storage every
  // 15 seconds keeps it awake, and the heartbeat lets the box notice if a run
  // stopped anyway.
  const keepAwake = setInterval(() => { setStatus({heartbeat: Date.now()}); }, 15000);
  let tab;
  try {
    tab = await chrome.tabs.create({url: 'about:blank', active: false});
    for (const site of SITES) {
      await setStatus({now: site.company});
      let r;
      try {
        r = await readCompany(tab.id, site);
      } catch (e) {
        r = {company: site.company, error: String(e), total: 0, out: [], bad: []};
      }
      results[site.company] = r;
      const {status} = await chrome.storage.local.get('status');
      status.companies[site.company] = r.blocked ? 'blocked by a bot check' : r.error ? 'error: ' + r.error :
        `read ${r.out.length} of ${r.total}` + (r.bad.length ? ` (FAILED: ${r.bad.join(', ')})` : '');
      await chrome.storage.local.set({status});
    }
  } finally {
    clearInterval(keepAwake);
    if (tab) chrome.tabs.remove(tab.id).catch(() => {});
  }

  const blocks = SITES.flatMap((s) => (results[s.company] ? results[s.company].out : []));
  let file = '';
  if (blocks.length) {
    file = `Fund-holdings-${today()}.txt`;
    const text = blocks.join('\n\n') + '\n';
    const bytes = new TextEncoder().encode(text);
    let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    await chrome.downloads.download({url: 'data:text/plain;base64,' + btoa(bin), filename: file, conflictAction: 'overwrite'});
  }
  await setStatus({state: 'done', now: '', finished: new Date().toLocaleString(), file});
  running = false;
}

chrome.runtime.onMessage.addListener((msg) => {
  if (msg === 'collect') collect();
});
