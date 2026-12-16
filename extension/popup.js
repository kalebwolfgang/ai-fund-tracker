const ORDER = ['WisdomTree', 'Global X', 'Invesco', 'Neuberger Berman'];
const go = document.getElementById('go');
const box = document.getElementById('status');
const auto = document.getElementById('auto');
const tokenInput = document.getElementById('token');
const keyState = document.getElementById('keyState');

async function show() {
  const {status, auto: isAuto = true, token} = await chrome.storage.local.get(['status', 'auto', 'token']);
  auto.checked = isAuto;
  keyState.textContent = token
    ? 'GitHub key saved. Files go straight to the project. Paste a new key below to replace it.'
    : 'No GitHub key yet. Until you add one, files are saved to your Downloads.';

  if (!status) { box.textContent = 'Click "Collect now". It takes about 2 minutes. You can close this box; it keeps going.'; return; }
  let running = status.state === 'running';
  const stalled = running && Date.now() - (status.heartbeat || 0) > 60000;
  if (stalled) running = false;
  go.disabled = running;
  const lines = ORDER.map((c) => {
    const v = status.companies && status.companies[c];
    return (v ? (v.startsWith('read') && !v.includes('FAILED') ? '✓ ' : '⚠ ') : (status.now === c ? '… ' : '• ')) +
      c + ': ' + (v || (status.now === c ? 'reading now' : running ? 'waiting' : 'not read'));
  });
  let top = running ? 'Collecting (started ' + status.started + ')' :
    'Last run (' + (status.how || 'by hand') + '): ' + (status.finished || '');
  let end = '';
  if (!running) {
    if (status.where === 'github') end = '\nSent ' + status.file + ' to GitHub.';
    else if (status.file) end = '\nSaved ' + status.file + ' to your Downloads.' + (status.uploadError ? ' (' + status.uploadError + '.)' : '');
    else end = '\nNothing was saved.';
  }
  if (stalled) {
    top = 'The last run stopped partway (started ' + status.started + ').';
    end = '\nClose any fund site tab it left open, then click "Collect now" to try again.';
  }
  box.textContent = top + '\n\n' + lines.join('\n') + end;
}

go.onclick = () => { chrome.runtime.sendMessage('collect'); setTimeout(show, 300); };
auto.onchange = () => chrome.storage.local.set({auto: auto.checked});
document.getElementById('save').onclick = async () => {
  const t = tokenInput.value.trim();
  if (!t) return;
  await chrome.storage.local.set({token: t});
  tokenInput.value = '';
  show();
};
chrome.storage.onChanged.addListener(show);
show();
