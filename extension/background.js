/* Fund holdings collector (private Chrome add-on, no AI).
   For each of the four companies it opens the company's site in one
   background tab, waits for the page to load like any visit, loads
   collect.js (the same reader code as the bookmark) into the page, and
   collects that company's funds into one text file.

   Where the file goes: if a GitHub key is saved in the add-on, the file is
   uploaded to data/inbox/ in kalebwolfgang/ai-fund-tracker, which starts the
   GitHub Action that files it. If there is no key, or the upload fails, the
   file is saved to Downloads instead so nothing is lost.

   When it runs: "Collect now", plus automatically on weekdays at 8am and
   8pm while Chrome is running. A run that was missed (computer off or asleep)
   happens the next time Chrome is running that day. The Windows task in
   routine/wake-task.xml wakes the computer for these runs and starts Chrome
   in the background if it isn't running.

   If a site shows a bot check that does not clear on its own, that company
   is marked "blocked" and skipped. Nothing tries to get around it. */

const SITES = [
  {company: 'WisdomTree', url: 'https://www.wisdomtree.com/us/products/megatrends/wtai'},
  {company: 'Global X', url: 'https://www.globalxetfs.com/'},
  {company: 'Invesco', url: 'https://www.invesco.com/us/en/financial-products/etfs.html'},
  {company: 'Neuberger Berman', url: 'https://www.nb.com/products/etfs/disrupters-etf'}
];
const REPO = 'kalebwolfgang/ai-fund-tracker';
const SLOTS = [8 * 60, 20 * 60];   // automatic runs: 8:00 and 20:00, local time, Monday to Friday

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

function toBase64(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

// Upload to data/inbox/ with GitHub's file API. Returns '' on success, or the reason it failed.
async function upload(file, text, token) {
  const url = `https://api.github.com/repos/${REPO}/contents/data/inbox/${file}`;
  const headers = {Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json', 'Content-Type': 'application/json'};
  let sha;
  const existing = await fetch(url, {headers});
  if (existing.ok) sha = (await existing.json()).sha;   // a file of the same name is still waiting: replace it
  const body = {message: `Inbox: ${file} (Chrome add-on)`, content: toBase64(text), branch: 'main'};
  if (sha) body.sha = sha;
  const res = await fetch(url, {method: 'PUT', headers, body: JSON.stringify(body)});
  if (res.ok) return '';
  if (res.status === 401) return 'GitHub key was refused (it may have expired)';
  if (res.status === 403 || res.status === 404) return 'GitHub key cannot write to the project';
  return 'GitHub upload failed (' + res.status + ')';
}

function notify(message) {
  chrome.notifications.create({type: 'basic', iconUrl: 'icon.png', title: 'Fund holdings', message});
}

let running = false;

async function collect(how) {
  if (running) return;
  running = true;
  const results = {};
  await chrome.storage.local.set({status: {state: 'running', how, started: new Date().toLocaleString(), heartbeat: Date.now(), companies: {}}});
  // Chrome puts an add-on to sleep after about 30 quiet seconds, even in the
  // middle of a long page read (Invesco takes a while). Touching storage every
  // 15 seconds keeps it awake, and the heartbeat lets the box notice if a run
  // stopped anyway.
  const keepAwake = setInterval(() => { setStatus({heartbeat: Date.now()}); }, 15000);
  let tab, ownWindow;
  try {
    // When Chrome was started in the background (by the wake-up task) there may
    // be no window to open a tab in: open a small minimized one and close it after.
    const windows = await chrome.windows.getAll({windowTypes: ['normal']});
    if (windows.length) {
      tab = await chrome.tabs.create({url: 'about:blank', active: false});
    } else {
      ownWindow = await chrome.windows.create({url: 'about:blank', state: 'minimized', focused: false});
      tab = ownWindow.tabs[0];
    }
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
    if (tab && !ownWindow) chrome.tabs.remove(tab.id).catch(() => {});
  }

  const problems = SITES.filter((s) => {
    const r = results[s.company];
    return !r || r.blocked || r.error || r.bad.length || !r.out.length;
  }).map((s) => s.company);
  const blocks = SITES.flatMap((s) => (results[s.company] ? results[s.company].out : []));
  let file = '', where = '', uploadError = '';
  if (blocks.length) {
    file = `Fund-holdings-${today()}.txt`;
    const text = blocks.join('\n\n') + '\n';
    const {token} = await chrome.storage.local.get('token');
    if (token) {
      try { uploadError = await upload(file, text, token); } catch (e) { uploadError = 'GitHub upload failed (' + e + ')'; }
      if (!uploadError) where = 'github';
    }
    if (where !== 'github') {
      await chrome.downloads.download({url: 'data:text/plain;base64,' + toBase64(text), filename: file, conflictAction: 'overwrite'});
      where = 'downloads';
    }
  }
  await setStatus({state: 'done', now: '', finished: new Date().toLocaleString(), file, where, uploadError, problems});
  // Close the add-on's own minimized window only now: if it is Chrome's last
  // window, Chrome may quit, and the upload above has to be finished first.
  if (ownWindow) await chrome.windows.remove(ownWindow.id).catch(() => {});
  if (how === 'automatic' && (problems.length || uploadError || !file)) {
    notify((problems.length ? 'Some companies could not be read: ' + problems.join(', ') + '. ' : '') +
           (uploadError ? uploadError + '; the file was saved to Downloads.' : '') +
           (!file ? 'Nothing was collected.' : ''));
  }
  running = false;
}

// ---------- automatic runs ----------
async function checkSchedule() {
  const {auto = true, lastSlots = {}} = await chrome.storage.local.get(['auto', 'lastSlots']);
  if (!auto) return;
  const now = new Date();
  const day = now.getDay();
  if (day === 0 || day === 6) return;   // weekdays only
  const minutes = now.getHours() * 60 + now.getMinutes();
  const due = SLOTS.filter((slot) => minutes >= slot && lastSlots[slot] !== today());
  if (!due.length || running) return;
  due.forEach((slot) => { lastSlots[slot] = today(); });
  await chrome.storage.local.set({lastSlots});
  collect('automatic');
}

function setUp() {
  // Every 5 minutes, so a run is noticed soon after the computer wakes up.
  chrome.alarms.create('check', {periodInMinutes: 5});
  checkSchedule();
}
// Right after installing or updating, don't start a run for a time that has
// already passed today; the next automatic run is the next 8am or 8pm.
chrome.runtime.onInstalled.addListener(async () => {
  const minutes = new Date().getHours() * 60 + new Date().getMinutes();
  const {lastSlots = {}} = await chrome.storage.local.get('lastSlots');
  SLOTS.filter((slot) => minutes >= slot).forEach((slot) => { lastSlots[slot] = today(); });
  await chrome.storage.local.set({lastSlots});
  setUp();
});
chrome.runtime.onStartup.addListener(setUp);
chrome.alarms.onAlarm.addListener((a) => { if (a.name === 'check') checkSchedule(); });

chrome.runtime.onMessage.addListener((msg) => {
  if (msg === 'collect') collect('by hand');
});
