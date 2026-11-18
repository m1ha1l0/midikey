// Talks to Python through Qt WebChannel (window.bridge).
const $ = (id) => document.getElementById(id);
const EFFECTS = ['volume', 'reverb', 'chorus'];

let lastState = null;

function render(state) {
  lastState = state;
  renderLooper(state);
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

// ── Looper ──
const GM = JSON.parse($('instrument').dataset.lbOptions).map((o) => o.label);
const LOOP_UI = {
  empty:     { badge: 'default', text: 'Empty',     button: 'Loop' },
  recording: { badge: 'danger',  text: 'Recording', button: 'Close loop' },
  playing:   { badge: 'success', text: 'Playing',   button: 'Mute' },
  muted:     { badge: 'warning', text: 'Muted',     button: 'Unmute' },
};
let loopBase = null;  // Date.now() when loop position was 0

function renderLooper(state) {
  const firstTaken = state.loopLength !== null;
  state.loops.forEach((loop, i) => {
    const ui = LOOP_UI[loop.state];
    $(`loop${i}-badge`).className = `lb-badge lb-badge--small lb-badge--${ui.badge}`;
    $(`loop${i}-badge`).textContent = ui.text;
    $(`loop${i}-label`).textContent = ui.button;
    $(`loop${i}-sound`).textContent = loop.state === 'empty' ? '' : GM[loop.program];
    $(`loop${i}-main`).className = 'lb-btn lb-btn--small ' + (loop.state === 'recording' ? 'lb-btn--danger' : 'lb-btn--secondary');
    $(`loop${i}-clear`).disabled = loop.state === 'empty';
  });
  const recording = state.loops.some((l) => l.state === 'recording');
  $('loop-hint').textContent = !firstTaken
    ? (recording ? 'Play, then press Close loop' : 'Press Loop, play, press again')
    : (recording ? 'Recording one full loop' : 'Loop length');
  loopBase = state.loopPos === null ? null : Date.now() - state.loopPos;
}

function animateLoop() {
  const s = lastState;
  if (s && loopBase !== null) {
    const pos = Date.now() - loopBase;
    if (s.loopLength) {
      $('loop-pos').value = ((pos % s.loopLength) / s.loopLength) * 1000;
      $('loop-time').textContent = (s.loopLength / 1000).toFixed(1) + ' s';
    } else {
      $('loop-pos').value = 0;
      $('loop-time').textContent = (pos / 1000).toFixed(1) + ' s';
    }
  } else if (s) {
    $('loop-pos').value = 0;
    $('loop-time').textContent = '';
  }
  requestAnimationFrame(animateLoop);
}
requestAnimationFrame(animateLoop);

[0, 1].forEach((i) => {
  $(`loop${i}-main`).addEventListener('click', () => window.bridge.loopPress(i));
  $(`loop${i}-clear`).addEventListener('click', () => window.bridge.loopClear(i));
});
