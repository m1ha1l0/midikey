// Talks to Python through Qt WebChannel (window.bridge).
const $ = (id) => document.getElementById(id);
const EFFECTS = ['volume', 'reverb', 'chorus'];

function render(state) {
  const names = state.keyboards;
  const on = names.length > 0;
  $('badge').className = 'lb-badge ' + (on ? 'lb-badge--success' : 'lb-badge--default');
  $('badge-text').textContent = on ? 'Connected' : 'No keyboard';
  $('name').textContent = on ? names.join(', ') : 'Plug in a USB MIDI keyboard';
  $('instrument')._lbSelect?.setValue(String(state.program));
  if ($('transpose')._lbSlider && $('transpose')._lbSlider.value !== state.transpose) $('transpose')._lbSlider.value = state.transpose;
  for (const key of EFFECTS) {
    const slider = $(key)._lbSlider;
    if (slider && slider.value !== state[key]) slider.value = state[key];
  }
}

new QWebChannel(qt.webChannelTransport, (channel) => {
  const bridge = channel.objects.bridge;
  window.bridge = bridge;
  bridge.saved.connect(onSaved);
  bridge.stateChanged.connect((json) => render(JSON.parse(json)));
  bridge.state((json) => render(JSON.parse(json)));
  $('instrument').addEventListener('lb-select-change', () =>
    bridge.setProgram(Number($('instrument')._lbSelect.getValue())));
  $('transpose').addEventListener('lb-slider-change', (e) => bridge.setTranspose(Math.round(e.detail.value)));
  for (const key of EFFECTS) {
    $(key).addEventListener('lb-slider-change', (e) => bridge.setEffect(key, Math.round(e.detail.value)));
  }
});

// ── Recording ──
let started = 0;
let ticker = null;

function clock(seconds) {
  const s = Math.floor(seconds);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

function setRecording(on) {
  $('record').className = 'lb-btn lb-btn--medium ' + (on ? 'lb-btn--danger' : 'lb-btn--primary');
  $('record-label').textContent = on ? 'Stop' : 'Record';
  $('icon-record').hidden = on;
  $('icon-stop').hidden = !on;
  $('record-time').textContent = on ? '0:00' : '';
  clearInterval(ticker);
  if (on) {
    started = Date.now();
    ticker = setInterval(() => { $('record-time').textContent = clock((Date.now() - started) / 1000); }, 250);
  }
}

$('record').addEventListener('click', () => {
  const on = $('record-label').textContent === 'Record';
  if (on) {
    $('saved').hidden = true;
    window.bridge.record();
  } else {
    window.bridge.stop();
    $('record').disabled = true;
    $('record-label').textContent = 'Saving…';
    $('record-time').textContent = '';
    clearInterval(ticker);
    return;
  }
  setRecording(true);
});

$('open-folder').addEventListener('click', () => window.bridge.openFolder());

function onSaved(path) {
  $('record').disabled = false;
  setRecording(false);
  $('saved').className = 'lb-banner lb-banner--m ' + (path ? 'lb-banner--success' : 'lb-banner--danger');
  $('saved').querySelector('.lb-banner__title').textContent = path ? 'Saved' : 'Not saved';
  $('saved-path').textContent = path ? path.split('/').pop() : 'Check the terminal for the reason.';
  $('open-folder').hidden = !path;
  $('saved').hidden = false;
}
