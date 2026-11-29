const $ = (id) => document.getElementById(id);
const stateLabels = { idle: 'STANDBY', listening: 'LISTENING...', processing: 'SPEECH DETECTED', thinking: 'THINKING...', speaking: 'ULTRON SPEAKING...', error: 'SYSTEM ERROR', initializing: 'INITIALIZING' };
let socket, retry = 800, currentState = 'idle', waveLevel = 0, targetWaveLevel = 0, terminated = false;

function connect() {
  const scheme = location.protocol === 'https:' ? 'wss' : 'ws';
  socket = new WebSocket(`${scheme}://${location.host}/ws`);
  socket.onopen = () => { retry = 800; if ($('online')) $('online').innerHTML = '<b></b> SYSTEMS ONLINE'; };
  socket.onmessage = ({ data }) => {
    const event = JSON.parse(data);
    if (event.type === 'system_stats') updateStats(event.data);
    else if (event.type === 'voice_state') setState(event.state);
    else if (event.type === 'audio_level') {
      targetWaveLevel = Math.max(0, Math.min(1, event.level));
      document.getElementById('particle-field')?.contentWindow?.postMessage({ type: 'ultron-audio', level: targetWaveLevel }, location.origin);
    }
    else if (event.type === 'conversation') appendMessage(event.role, event.text, event.timestamp);
    else if (event.type === 'conversation_clear') $('messages').replaceChildren();
    else if (event.type === 'session_terminated') {
      $('messages').replaceChildren();
      appendMessage('system', 'Chat ended. Listening for a new prompt.', event.timestamp);
      $('chat-end').disabled = false;
      setState('listening');
    }
    else if (event.type === 'shutdown') {
      terminated = true;
      setState('shutting_down');
      $('terminate').textContent = 'ULTRON TERMINATED';
      $('terminate').disabled = true;
      $('chat-end').disabled = true;
      $('mic').disabled = true;
      $('chat-input').disabled = true;
      appendMessage('system', 'ULTRON has been shut down.', event.timestamp);
    }
    else if (event.type === 'error') {
      $('terminate').disabled = false;
      $('chat-end').disabled = false;
      appendMessage('error', event.message, new Date().toLocaleTimeString());
    }
  };
  socket.onclose = () => {
    if ($('online')) $('online').innerHTML = '<b></b> RECONNECTING';
    if (!terminated) { setTimeout(connect, retry); retry = Math.min(retry * 1.7, 10000); }
  };
  socket.onerror = () => socket.close();
}
function send(payload) { if (socket?.readyState === WebSocket.OPEN) { socket.send(JSON.stringify(payload)); return true; } appendMessage('error', 'Connection is offline. Reconnecting…', new Date().toLocaleTimeString()); return false; }
function setState(state) { currentState = state; $('voice-state').textContent = stateLabels[state] || state.toUpperCase(); $('mic').classList.toggle('active', ['listening', 'processing'].includes(state)); $('mic').setAttribute('aria-label', state === 'listening' ? 'Stop voice input' : 'Start voice input'); if (!['listening', 'speaking'].includes(state)) { targetWaveLevel = 0; document.getElementById('particle-field')?.contentWindow?.postMessage({ type: 'ultron-audio', level: 0 }, location.origin); } }
function appendMessage(role, text, time) { const box = document.createElement('article'); box.className = `message ${role === 'error' ? 'error' : ''}`; const title = role === 'user' ? 'YOU' : role === 'ultron' ? 'ULTRON' : 'SYSTEM'; const header = document.createElement('header'); const name = document.createElement('b'); name.textContent = `> ${title}`; const stamp = document.createElement('time'); stamp.textContent = time || ''; header.append(name, stamp); const body = document.createElement('p'); body.textContent = text; box.append(header, body); $('messages').append(box); $('messages').scrollTop = $('messages').scrollHeight; }
function renderMetric(key, value, detail) {
  const available = value != null && Number.isFinite(Number(value));
  const usage = available ? Math.max(0, Math.min(100, Number(value))) : 0;
  $(`${key}-value`).textContent = available ? `${Math.round(usage)}%` : 'N/A';
  $(`${key}-bar`).style.width = `${usage}%`;
  if (detail) $(`${key}-detail`).textContent = detail;
  const dots = $(`${key}-dots`);
  const lit = Math.round(usage / 100 * dots.children.length);
  [...dots.children].forEach((dot, index) => dot.classList.toggle('lit', index < lit));
}
function updateStats(d) {
  renderMetric('cpu', d.cpu, 'PROCESSOR UTILIZATION');
  renderMetric('gpu', d.gpu?.percent, 'GRAPHICS UTILIZATION');
  renderMetric('ram', d.ram, `${d.ram_used} / ${d.ram_total} GB USED`);
}
function drawGraph(canvas, value) { const ctx = canvas.getContext('2d'), w = canvas.width, h = canvas.height; canvas.dataset.history = [...(canvas.dataset.history ? JSON.parse(canvas.dataset.history) : []), value].slice(-60).join(','); const values = canvas.dataset.history.split(',').map(Number); ctx.clearRect(0, 0, w, h); ctx.beginPath(); values.forEach((v, i) => { const x = i * w / 59, y = h - 3 - v / 100 * (h - 6); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.strokeStyle = '#dc1823'; ctx.lineWidth = 1.4; ctx.stroke(); }
$('chat-form').addEventListener('submit', (e) => { e.preventDefault(); const input = $('chat-input'), text = input.value.trim(); if (!text) return; send({ type: 'chat', text }); input.value = ''; input.style.height = 'auto'; });
$('chat-input').addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('chat-form').requestSubmit(); } });
$('chat-input').addEventListener('input', (e) => { e.target.style.height = 'auto'; e.target.style.height = `${Math.min(e.target.scrollHeight, 120)}px`; });
$('mic').addEventListener('click', () => { if (currentState === 'listening' || currentState === 'processing') send({ type: 'stop_listening' }); else send({ type: 'listen' }); });
$('chat-end').addEventListener('click', () => {
  if (terminated) return;
  $('chat-end').disabled = true;
  if (!send({ type: 'terminate_chat' })) $('chat-end').disabled = false;
});
$('terminate').addEventListener('click', () => {
  if (terminated) return;
  $('terminate').disabled = true;
  $('terminate').setAttribute('aria-label', 'Shutting down ULTRON');
  if (!send({ type: 'terminate_ultron' })) $('terminate').disabled = false;
});
setInterval(() => { $('clock').textContent = new Intl.DateTimeFormat(undefined, { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(new Date()); }, 500);
connect();

const particleFrame = document.getElementById('particle-field');
window.addEventListener('pointermove', event => {
  particleFrame?.contentWindow?.postMessage(
    { type: 'ultron-pointer', x: event.clientX, y: event.clientY },
    location.origin,
  );
});
for (const key of ['cpu', 'gpu', 'ram']) for (let i = 0; i < 30; i++) $(`${key}-dots`).append(document.createElement('i'));
const audioCanvas = $('audio-particles'), audioContext = audioCanvas.getContext('2d');
function resizeAudioCanvas() {
  const rect = audioCanvas.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
  audioCanvas.width = Math.max(1, Math.round(rect.width * dpr)); audioCanvas.height = Math.max(1, Math.round(rect.height * dpr));
  audioContext.setTransform(dpr, 0, 0, dpr, 0, 0);
}
new ResizeObserver(resizeAudioCanvas).observe(audioCanvas); resizeAudioCanvas();
function animateAudioParticles() {
  const width = audioCanvas.clientWidth, height = audioCanvas.clientHeight, mid = height / 2, time = performance.now() / 1000;
  waveLevel += (targetWaveLevel - waveLevel) * .2;
  audioContext.clearRect(0, 0, width, height);
  const active = ['listening', 'speaking'].includes(currentState), amplitude = active ? waveLevel : currentState === 'thinking' ? .12 : .025;
  const count = Math.max(52, Math.floor(width / 2.3));
  for (let i = 0; i < count; i++) {
    const t = i / (count - 1), taper = Math.pow(Math.sin(Math.PI * t), .55);
    const x = t * width;
    const y = mid + Math.sin(t * 45 - time * 8) * (2 + amplitude * height * .62) * taper;
    const radius = .7 + taper * (1.1 + amplitude * 1.7);
    audioContext.beginPath(); audioContext.arc(x, y, radius, 0, Math.PI * 2);
    audioContext.fillStyle = i % 5 === 0 ? `rgba(255,255,255,${.45 + amplitude * .5})` : `rgba(255,24,35,${.35 + taper * .5 + amplitude * .35})`;
    audioContext.fill();
  }
  requestAnimationFrame(animateAudioParticles);
}
animateAudioParticles();

const menuToggle = $('menu-toggle'), menu = $('top-menu'), panel = $('settings-panel'), panelBackdrop = $('panel-backdrop');
const panelClose = document.querySelector('.panel-close');
function closePanel() {
  panel.hidden = true;
  panelBackdrop.hidden = true;
  menu.hidden = true;
  menuToggle.setAttribute('aria-expanded', 'false');
  menuToggle.setAttribute('aria-label', 'Open menu');
}
function openPanel(name) {
  const isSettings = name === 'settings';
  $('panel-title').textContent = isSettings ? 'SETTINGS' : 'ABOUT';
  $('settings-content').hidden = !isSettings;
  $('api-content').hidden = !isSettings;
  $('about-content').hidden = isSettings;
  panel.hidden = false;
  panelBackdrop.hidden = false;
  menu.hidden = true;
  menuToggle.setAttribute('aria-expanded', 'false');
  menuToggle.setAttribute('aria-label', 'Open menu');
  panelClose.focus();
}
menuToggle.addEventListener('click', () => {
  const opening = menu.hidden;
  menu.hidden = !opening;
  menuToggle.setAttribute('aria-expanded', String(opening));
  menuToggle.setAttribute('aria-label', opening ? 'Close menu' : 'Open menu');
});
menu.querySelectorAll('[data-panel]').forEach(button => button.addEventListener('click', () => openPanel(button.dataset.panel)));
panelClose.addEventListener('click', closePanel);
panelBackdrop.addEventListener('click', closePanel);
document.addEventListener('keydown', event => { if (event.key === 'Escape') closePanel(); });
document.addEventListener('click', event => {
  if (!menu.hidden && !event.target.closest('.menu-wrap')) {
    menu.hidden = true;
    menuToggle.setAttribute('aria-expanded', 'false');
    menuToggle.setAttribute('aria-label', 'Open menu');
  }
});

const voiceForm = $('voice-settings-form');
const rangeOutputs = {
  speed: value => `${Number(value).toFixed(2)}×`,
  pitch: value => `${Number(value) > 0 ? '+' : ''}${Number(value).toFixed(1)} st`,
  metallic: value => `${Number(value).toFixed(1)}×`,
  modulation_depth: value => `${Math.round(Number(value) * 100)}%`,
  modulation_rate: value => `${Number(value).toFixed(0)} Hz`,
  saturation: value => `${Number(value).toFixed(1)}×`,
  brightness: value => `${(Number(value) / 1000).toFixed(1)} kHz`,
  output_level: value => `${Math.round(Number(value) * 100)}%`,
};
function updateRangeOutput(input) {
  const output = $(`${input.name.replace('modulation_', 'mod-').replace('output_', 'output-').replace('brightness', 'brightness')}-value`);
  if (output) output.textContent = rangeOutputs[input.name](input.value);
}
function loadVoiceSettings(settings) {
  for (const input of voiceForm.elements) {
    if (input.name && settings[input.name] !== undefined) {
      input.value = settings[input.name];
      if (input.type === 'range') updateRangeOutput(input);
    }
  }
}
voiceForm.querySelectorAll('input[type="range"]').forEach(input => input.addEventListener('input', () => updateRangeOutput(input)));
function showFormStatus(element, text, kind = '') {
  element.textContent = text;
  element.className = `form-status${kind ? ` ${kind}` : ''}`;
}
async function readSettings() {
  try {
    const response = await fetch('/api/settings', { credentials: 'same-origin' });
    if (!response.ok) throw new Error('Unable to load settings.');
    const data = await response.json();
    loadVoiceSettings(data.voice);
    if (data.api_key_configured) showFormStatus($('api-key-status'), 'A Gemini API key is already configured. Saving a new one replaces it.');
  } catch (error) {
    showFormStatus($('voice-settings-status'), error.message, 'error');
  }
}
voiceForm.addEventListener('submit', async event => {
  event.preventDefault();
  const button = voiceForm.querySelector('button[type="submit"]');
  button.disabled = true;
  showFormStatus($('voice-settings-status'), 'Saving locally…');
  const settings = Object.fromEntries(new FormData(voiceForm));
  for (const key of Object.keys(rangeOutputs)) settings[key] = Number(settings[key]);
  try {
    const response = await fetch('/api/settings/voice', {
      method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(settings),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Could not save voice settings.');
    loadVoiceSettings(data.settings);
    showFormStatus($('voice-settings-status'), 'Voice settings saved to .env and applied.', 'success');
  } catch (error) {
    showFormStatus($('voice-settings-status'), error.message, 'error');
  } finally { button.disabled = false; }
});
$('api-key-form').addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget, input = $('api-key'), button = form.querySelector('button[type="submit"]');
  button.disabled = true;
  showFormStatus($('api-key-status'), 'Saving locally…');
  try {
    const response = await fetch('/api/settings/api-key', {
      method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ api_key: input.value }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Could not save API key.');
    input.value = '';
    showFormStatus($('api-key-status'), data.saved ? 'API key saved to the local .env file.' : 'Could not save API key.', data.saved ? 'success' : 'error');
  } catch (error) {
    showFormStatus($('api-key-status'), error.message, 'error');
  } finally { button.disabled = false; }
});
readSettings();

