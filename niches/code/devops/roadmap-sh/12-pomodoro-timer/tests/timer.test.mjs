// tests/timer.test.mjs - Check elapsed time, settings, and the complete four-session cycle.

import assert from 'node:assert/strict';
import { Timer } from '../timer.mjs';

// Pausing preserves the remainder even after a long break from the page
const timer = new Timer();
assert.equal(timer.remaining, 25 * 60000);
timer.start(0);
timer.pause(1000);
assert.equal(timer.remaining, 1499000);
timer.start(9000000);
assert.equal(timer.tick(9001000), null);
assert.equal(timer.remaining, 1498000);
timer.reset();
assert.equal(timer.remaining, 1500000);
assert.equal(timer.completed, 0);

// Late callbacks complete one session and leave the next paused
const cycle = new Timer({ work: 0.01, short: 0.02, long: 0.03 });
let now = 0;
for (let work = 1; work <= 4; work += 1) {
  cycle.start(now);
  assert.equal(cycle.tick(now + 599), null);
  assert.equal(cycle.tick(now + 50000), 'work');
  assert.equal(cycle.completed, work);
  assert.equal(cycle.phase, work === 4 ? 'long' : 'short');
  assert.equal(cycle.running, false);
  assert.equal(cycle.tick(now + 999999), null);
  assert.equal(cycle.completed, work);
  cycle.start(now + 50000);
  assert.equal(cycle.pause(now + 50000 + cycle.remaining), work === 4 ? 'long' : 'short');
  assert.equal(cycle.phase, 'work');
  now += 100000;
}

// Invalid settings leave the previous state intact
for (const bad of [0, -1, NaN, Infinity, 181, '', 'oops']) {
  assert.throws(() => cycle.configure({ work: bad, short: 5, long: 15 }));
  assert.equal(cycle.completed, 4);
}
cycle.configure({ work: 1, short: 2, long: 3 });
assert.equal(cycle.remaining, 60000);
assert.equal(cycle.completed, 0);
console.log('Timer pause/resume, deadline, four-session cycle, reset and validation passed');
