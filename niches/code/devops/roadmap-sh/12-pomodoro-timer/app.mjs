// 12-pomodoro-timer/app.mjs - Connect the timer to accessible controls and a short completion tone.

import { Timer } from './timer.mjs';

// Keep one timer and one audio context for this page session
const timer = new Timer();
const labels = { work: 'Work', short: 'Short break', long: 'Long break' };
const elements = Object.fromEntries(['phase', 'clock', 'count', 'start', 'pause', 'reset',
  'status', 'settings', 'intervals', 'sound', 'audio-status'].map(id => [id, document.getElementById(id)]));
let audio;

// Unlock audio from the Start gesture; unavailable sound never blocks the timer
function prepareSound() {
  if (!elements.sound.checked) return;
  try {
    audio ??= new (window.AudioContext || window.webkitAudioContext)();
    audio.resume().catch(() => { elements['audio-status'].textContent = 'Sound unavailable. Visual alerts remain active.'; });
  } catch {
    elements['audio-status'].textContent = 'Sound unavailable. Visual alerts remain active.';
  }
}

// Limit the oscillator to a quiet half-second tone
function notify(ended) {
  if (!ended) return;
  elements.status.textContent = `${labels[ended]} finished. ${labels[timer.phase]} is ready. Press Start.`;
  if (!elements.sound.checked || !audio || audio.state !== 'running') return;
  const oscillator = audio.createOscillator();
  const gain = audio.createGain();
  oscillator.frequency.value = 660;
  gain.gain.setValueAtTime(0.15, audio.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.5);
  oscillator.connect(gain).connect(audio.destination);
  oscillator.start();
  oscillator.stop(audio.currentTime + 0.5);
}

// Use text nodes so configuration never becomes markup
function render() {
  const seconds = Math.ceil(timer.remaining / 1000);
  const time = `${Math.floor(seconds / 60).toString().padStart(2, '0')}:${(seconds % 60).toString().padStart(2, '0')}`;
  elements.clock.textContent = time;
  elements.phase.textContent = labels[timer.phase];
  elements.count.textContent = `${timer.completed} work session${timer.completed === 1 ? '' : 's'} completed`;
  elements.start.disabled = timer.running;
  elements.pause.disabled = !timer.running;
  elements.intervals.disabled = timer.running;
  elements.start.textContent = timer.remaining < timer.lengths[timer.phase] ? 'Resume' : 'Start';
  document.title = `${time} · ${labels[timer.phase]} · Pomodoro`;
}

// Treat each control as an explicit state transition
function start() {
  prepareSound();
  timer.start(performance.now());
  elements.status.textContent = `${labels[timer.phase]} in progress.`;
  render();
}

// Announce completion if the deadline fell between callbacks and this click
function pause() {
  const ended = timer.pause(performance.now());
  if (ended) notify(ended);
  else elements.status.textContent = 'Paused. Resume when ready.';
  render();
}

// Resetting never adds a completed session
function reset() {
  timer.reset();
  elements.status.textContent = `${labels[timer.phase]} reset.`;
  render();
}

// Validate the whole settings form before replacing the current cycle
function configure(event) {
  event.preventDefault();
  try {
    timer.configure(Object.fromEntries(new FormData(elements.settings)));
    elements.status.textContent = 'Settings applied. A fresh work session is ready.';
  } catch (error) {
    elements.status.textContent = error.message;
  }
  render();
}

// The interval only schedules rendering; elapsed time comes from the deadline
function update() {
  notify(timer.tick(performance.now()));
  render();
}

// Native buttons and form controls retain their keyboard behavior
for (const [id, handler] of Object.entries({ start, pause, reset })) {
  elements[id].addEventListener('click', handler);
}
elements.settings.addEventListener('submit', configure);
setInterval(update, 200);
document.addEventListener('visibilitychange', update);
render();
