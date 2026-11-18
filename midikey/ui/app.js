// Talks to Python through Qt WebChannel (window.bridge).
const $ = (id) => document.getElementById(id);
const EFFECTS = ['volume', 'reverb', 'chorus'];
const GM = window.GM_NAMES;

// ── Instrument: searchable, alphabetical ──
// Typing filters by word starts: "pi" -> Piano, Piccolo, Pizzicato Strings; "ac gu" -> Acoustic Guitar.
const startsWords = (label, q) => {
  const words = label.toLowerCase().split(/[\s()+-]+/).filter(Boolean);
  return q.trim().split(/\s+/).every((part) => words.some((w) => w.startsWith(part)));
};
const instrumentInput = $('instrument-input');
let currentProgram = 0;
const instrument = new LB.Dropdown($('instrument'), {
  filterFn: (option, q) => !q || startsWords(option.label, q),
  onChange: (value) => {
    if (value !== '') {
      currentProgram = Number(value);
      window.bridge?.setProgram(currentProgram);
    }
  },
});
instrument.setOptions(GM.map((label, i) => ({ value: String(i), label }))
  .sort((a, b) => a.label.localeCompare(b.label)));
// Click to search: select the name so typing replaces it.
instrumentInput.addEventListener('focus', () => instrumentInput.select());
// Leaving with half-typed text puts the current instrument back.
instrumentInput.addEventListener('blur', () => setTimeout(() => {
  if (document.activeElement !== instrumentInput) instrument.setValue(GM[currentProgram]);
}, 150));

let lastState = null;

function render(state) {
  lastState = state;
  renderLooper(state);
  const names = state.keyboards;
  const on = names.length > 0;
  $('badge').className = 'lb-badge lb-badge--small ' + (on ? 'lb-badge--success' : 'lb-badge--default');
  $('badge-text').textContent = on ? 'Connected' : 'No keyboard';
  $('name').textContent = on ? names.join(', ') : 'Plug in a USB MIDI keyboard';
  currentProgram = state.program;
  if (document.activeElement !== instrumentInput) instrument.setValue(GM[state.program]);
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
  clearInterval(ticker);
  if (on) {
    started = Date.now();
    $('record-label').textContent = 'Stop 0:00';
    ticker = setInterval(() => { $('record-label').textContent = 'Stop ' + clock((Date.now() - started) / 1000); }, 250);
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
    clearInterval(ticker);
    return;
  }
  setRecording(true);
});

$('reset').addEventListener('click', () => window.bridge.resetSound());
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
const LOOP_UI = {
  empty:     { badge: 'default', text: 'Empty',     button: 'Add loop' },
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
    const empty = loop.state === 'empty';
    $(`loop${i}-clear`).style.visibility = empty ? 'hidden' : '';  // keeps buttons aligned
    $(`loop${i}`).classList.toggle('mk-loop--empty', empty);
    $(`loop${i}-icon-add`).hidden = !empty;
    $(`loop${i}-icon-loop`).hidden = empty;
  });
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
