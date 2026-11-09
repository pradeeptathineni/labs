// 12-pomodoro-timer/timer.mjs - Keep elapsed time and work/break transitions independent of the DOM.

// Reject settings before replacing any current state
export function durations(values) {
  const result = {};
  for (const key of ['work', 'short', 'long']) {
    const minutes = Number(values[key]);
    if (!Number.isFinite(minutes) || minutes < 0.01 || minutes > 180) {
      throw new Error('Each interval must be between 0.01 and 180 minutes.');
    }
    result[key] = minutes * 60000;
  }
  return result;
}

// Store an absolute monotonic deadline instead of subtracting interval callbacks
export class Timer {
  // Begin with a paused work session
  constructor(values = { work: 25, short: 5, long: 15 }) {
    this.configure(values);
  }

  // Applying settings deliberately starts a fresh cycle
  configure(values) {
    const next = durations(values);
    this.lengths = next;
    this.phase = 'work';
    this.completed = 0;
    this.running = false;
    this.remaining = next.work;
  }

  // Resume the saved remainder without counting paused time
  start(now) {
    if (!this.running) {
      this.deadline = now + this.remaining;
      this.running = true;
    }
  }

  // Finish a session once and leave its successor paused for the user
  tick(now) {
    if (!this.running) return null;
    this.remaining = Math.max(0, this.deadline - now);
    if (this.remaining > 0) return null;
    const ended = this.phase;
    if (ended === 'work') {
      this.completed += 1;
      this.phase = this.completed % 4 === 0 ? 'long' : 'short';
    } else {
      this.phase = 'work';
    }
    this.running = false;
    this.remaining = this.lengths[this.phase];
    return ended;
  }

  // Process a deadline before pausing so a completed session still counts
  pause(now) {
    const ended = this.tick(now);
    this.running = false;
    return ended;
  }

  // Restart only the current session; completed work stays recorded
  reset() {
    this.running = false;
    this.remaining = this.lengths[this.phase];
  }
}
