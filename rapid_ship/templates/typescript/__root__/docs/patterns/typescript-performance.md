---
task: Find slow code
reference: "{{directory}}src/profiling.tsx"
enforced_by:
  - "test:{{directory}}src/profiling.test.tsx::the profiling entry point renders on a small input"
---

# Find slow code

Measure before you speed code up. Profile the slow path in the browser, and change the code that the profile points to, not the code that looks slow.

This applies whenever the app is too slow. Wrap the slow part of the tree in `<Profiled>` from `{{directory}}src/profiling.tsx`, record the interaction in the browser's Performance panel and in React DevTools' Profiler, and record it again after the change to confirm the gain.

The bypass this bans is speeding code up by guesswork, and judging speed in a test. `./devctl check` never runs a profiler, because timings are not deterministic: `{{directory}}src/profiling.test.tsx` checks only that `<Profiled>` renders a small input and reports a sample.

## Wrap the slow path

```tsx
<Profiled id="results" onSample={keep}>
  <Results />
</Profiled>
```

`id` names the wrapper in the profile. `onSample` receives a `Sample` for each commit of the tree inside: its `id`, its `phase` (`mount` or an update) and `actualDuration`, the milliseconds that React spent rendering that tree. Lint bans `console`, so `keep` stores each sample where you can read it, such as an array.

## Record a profile

React turns its profiler off in an ordinary production build, so profile the development server. Its timings are slower than production's, so compare two profiles of the same interaction instead of comparing one with a number.

1. In the directory that holds `package.json`, run `npm run dev` and open the address that Vite prints.
2. For the browser's Performance panel, open the developer tools of Chrome or another Chromium browser, choose Performance, press Record, repeat the slow interaction and press Stop. A development build adds React's own tracks to the recording: Scheduler and Components.
3. For React DevTools' Profiler, install the React Developer Tools browser extension, open its Profiler tab, press the record button, repeat the interaction and press the button again to stop.

To profile a production build, use React's profiling build. There, the Components track lists only the components inside a `<Profiled>`, unless the extension is on, so the wrapper chooses what the profile shows.

## Read the profile

In the Performance panel:

- The Main track is a flame chart that runs left to right in time. A bar's width is how long the function ran, and the bars under it are the functions it called.
- The panel marks a task longer than 50 ms, a long task, with a red triangle. Start with the longest.
- The Bottom-Up tab ranks functions by self time, the time in their own code.
- In the Scheduler track, a render pass has the phases Update, Render, Commit and Remaining Effects. When the Render phase is long, the Components track shows which components made it long. Each entry there is one component, its width is the time that the component and its descendants took, and a darker entry spent more time in its own code.

In React DevTools' Profiler:

- The bars at the top are the commits, in time order. Select one; a taller bar took longer.
- The flamegraph shows the component tree at the selected commit. A bar's width is the time that the component and its descendants took when they last rendered; a gray bar did not render in that commit.
- The ranked chart lists the components that rendered in the selected commit, the slowest first.
- Turn on "Record why each component rendered while profiling" in the Profiler's settings to see what made each one render.

## Lessons

- `Profiled` wraps React's `<Profiler>` and nothing else, so profiling any part of the app takes one wrapper and an `id`.
- `onSample` gets a plain `Sample` of three fields, not React's six `onRender` arguments, so the caller depends only on what it uses and a test can pass an ordinary function.
- `Profiled` reads no environment and starts no process, so each recording profiles the same code.
- `profiling.test.tsx` renders `<App />` inside `<Profiled>` and checks that React reports at least one sample with that id, never how long the render took.
