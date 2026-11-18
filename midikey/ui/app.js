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
  for (const key of EFFECTS) {
    const slider = $(key)._lbSlider;
    if (slider && slider.value !== state[key]) slider.value = state[key];
  }
}

new QWebChannel(qt.webChannelTransport, (channel) => {
  const bridge = channel.objects.bridge;
  window.bridge = bridge;
  bridge.stateChanged.connect((json) => render(JSON.parse(json)));
  bridge.state((json) => render(JSON.parse(json)));
  $('instrument').addEventListener('lb-select-change', () =>
    bridge.setProgram(Number($('instrument')._lbSelect.getValue())));
  for (const key of EFFECTS) {
    $(key).addEventListener('lb-slider-change', (e) => bridge.setEffect(key, Math.round(e.detail.value)));
  }
});
