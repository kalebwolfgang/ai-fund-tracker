const ORDER = ['WisdomTree', 'Global X', 'Invesco', 'Neuberger Berman'];
const go = document.getElementById('go');
const box = document.getElementById('status');

async function show() {
  const {status} = await chrome.storage.local.get('status');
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
  let top = running ? 'Collecting (started ' + status.started + ')' : 'Last run: ' + (status.finished || '');
  let end = !running && status.file ? '\nSaved ' + status.file + ' to your Downloads.' : '';
  if (!running && !status.file) end = '\nNothing was saved.';
  if (stalled) {
    top = 'The last run stopped partway (started ' + status.started + ').';
    end = '\nClose any fund site tab it left open, then click "Collect now" to try again.';
  }
  box.textContent = top + '\n\n' + lines.join('\n') + end;
}

go.onclick = () => { chrome.runtime.sendMessage('collect'); setTimeout(show, 300); };
chrome.storage.onChanged.addListener(show);
show();
