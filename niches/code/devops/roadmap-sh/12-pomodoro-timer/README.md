# Pomodoro Timer

Source: [roadmap.sh](https://roadmap.sh/projects/pomodoro-timer)

## Exercise definition

Read the [original exercise definition](https://roadmap.sh/projects/pomodoro-timer).

## Solution

A dependency-free browser app uses HTML, CSS and JavaScript modules. From the repository root:

```bash
lab=niches/code/devops/roadmap-sh/12-pomodoro-timer
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$lab"
```

Open <http://127.0.0.1:8765>. Stop the local server with Ctrl-C when finished. Modules need an HTTP server rather than opening the HTML file directly.

- Start begins the displayed session. Pause preserves its remaining time, and Resume continues it. Reset session restarts only the current session and preserves completed work.
- Defaults are 25 minutes of work, 5 minutes for a short break and 15 minutes for a long break. Every fourth completed work session selects a long break.
- Each next session waits for Start. A delayed callback completes only the active session, so leaving a tab in the background does not invent completed work.
- Pause to edit settings. Applying lengths between 0.01 and 180 minutes starts a fresh work cycle and clears the count. Fractional minutes allow quick checks.
- A checked Sound option prepares Web Audio on Start and plays a short tone at completion. Visible completion notices remain available if sound is unavailable. No notification permission is needed.
- Native buttons, visible focus outlines, labeled inputs and a live status region support keyboard use. Changing seconds stay outside the live region. The layout stacks settings on narrow screens.
- This page keeps state only while it is open. Refresh clears the session. It has no account, storage, external requests or deployment step.

### Timer decisions

[The state model](timer.mjs) is independent of [the browser controls](app.mjs). The interval schedules repainting; a deadline based on [performance.now](https://developer.mozilla.org/en-US/docs/Web/API/Performance/now) measures elapsed time rather than counting callbacks. This avoids accumulated interval drift and wall-clock corrections. Browser suspension and OS sleep can still delay callbacks or stop the monotonic clock on some platforms. This is a practice timer, not a wake-up alarm or a persistent background service.

### Checks

```bash
node "$lab/tests/timer.test.mjs"
```

On 2026-11-09, these checks passed with Node v16.20.0 on macOS: default lengths, pause/resume without counting paused time, reset without adding sessions, a delayed callback, all four work/break transitions, no duplicate completion, and invalid settings preserving existing state.

Edge browser checks on the same Mac also passed:

1. Apply Work `0.05`, Short break `0.01`, Long break `0.02` for three-second work sessions.
2. Start, pause and resume with Enter. Settings are disabled while running. Finish work and observe one completed session and a paused short break.
3. Start each next session until the fourth completed work session selects a long break and the count reads four.
4. Enter Work `0` and apply. Native validation refuses it without clearing the count.
5. Restore `25`, `5`, `15` and apply. Start and reset. Work returns to `25:00`, paused, with zero completed sessions.
6. Inspect at 375 × 812 pixels and at the desktop viewport. There was no horizontal overflow, and the browser reported no warning or error messages.

The sound-enabled path ran during completion checks without a browser error. Audible output and a screen reader were not independently verified. Other browsers and a full 25-minute real-time session were not checked. The linked exercise supplied the requirements; no upstream UI or code was copied.

## Takeaways

## Applications
