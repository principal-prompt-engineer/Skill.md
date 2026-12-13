---
name: loading-screens
description: Add one of five themed loading screens (skyline sweep, staged progress bar, spinner ring, minimal text, corner status pill) to any web app, with progress, done and error-with-retry states, in the app's own colours and font. Use when an app needs a loading, startup or fetching state, or needs to let the user compare loading screens before choosing one.
---

# Loading screens

Five loading screens behind one small API, no dependencies. Each shows progress, finishes with a fade, and has an error state with a Try again button. They take the host app's theme from CSS variables, so a loader in a teal app looks teal and one in a light app looks light.

## Clone rule (read first)
The code in "Source" below is the working kit. **Paste it verbatim into its own `<script>`; do not rewrite, restyle or "improve" it.** Writing the loaders from this prose gives look-alikes that drift (spacing, animation, fail state). To change a look, set the `--lk-*` variables in the host page. To change behaviour, change that one value in the pasted code and say so. You write only the glue: the variables and the calls.

## The five screens
| id | Look | Use when |
|---|---|---|
| `skyline-bar` | Dusk gradient, building silhouette, wide title, sweeping bar (no percentage) | A hero start-up for a visual app, progress unknown |
| `staged-progress` | Title, a status line naming the stage, a true progress bar and a percentage | You know the stages and can report real progress |
| `spinner-ring` | Black screen, one ring, tracked caption; fades itself out after 8 s if the app stalls | The smallest overlay that still feels alive |
| `minimal-text` | One centred line | Tools and utilities where the load is brief |
| `status-pill` | No overlay: a corner pill reports what is loading; the app stays visible | Apps that are usable while loading |

## API
```js
const l = LoaderKit.create('staged-progress', {
  parent,        // element to cover (position: relative); default document.body
  title,         // app name; default 'Loading'
  subtitle,      // first status line
  tip,           // small line under the bar (skyline-bar only)
  accent,        // overrides the theme accent for this loader
  failsafeMs,    // fade out by itself after this long; spinner-ring defaults to 8000, others 0 (never)
  onDone,        // called about half a second after done()
  onRetry        // called by Try again; default reloads the page
});
l.set(0.4, 'Building roads…');   // progress 0..1 and an optional status line
l.done('Ready');                 // fills the bar and fades out (the pill turns green and stays)
l.fail('Could not load.');       // swaps in the message and a Try again button
l.destroy();                     // removes it immediately
LoaderKit.list                   // [{ id, name, from, accent, desc }] for building a picker
```
The overlay is absolutely positioned over `parent`, so give `parent` `position: relative` and a height. Call `set` with real progress where you have it; where you do not, skip it and call `done()` when the app is ready. Always offer a failure path: call `fail()` on a rejected load, and pass `onRetry` to re-run the load rather than reloading the page.

## Theme: the loaders take the host app's look
Set any of these on `:root` (or on `parent`); anything left unset keeps the screen's own look.

| Variable | Used for |
|---|---|
| `--lk-bg` | background (the dark end of gradients; the skyline silhouette) |
| `--lk-bg-2` | second gradient colour (skyline middle, staged-progress centre) |
| `--lk-glow` | skyline horizon glow |
| `--lk-text` | all text |
| `--lk-accent` | progress bar, ring, status line, pill dot (default: each screen's own accent) |
| `--lk-track` | empty part of the progress bar |
| `--lk-panel`, `--lk-border` | the status pill |
| `--lk-error`, `--lk-ok` | error text and Try again border; the ready dot |
| `--lk-font` | font stack |

Point them at the host's own variables so they never drift: `--lk-bg: var(--bg); --lk-accent: var(--accent); --lk-text: var(--fg);`. On a light app set `--lk-bg` light and `--lk-text` dark, and set `--lk-track` to a dark translucent colour. Values are read when the loader is created.

## Choosing and comparing
To let people compare the five in their own app, build a picker from `LoaderKit.list` and re-create the loader on change (the example does this with a select, Reload and Show error). For a full compare-and-choose walk-through with a header, pair this skill with the `compare-header` skill.

## Verify (run it, do not assume)
Serve the page in headless Chromium (Playwright) and watch `pageerror` and console errors. For each id: create it, call `set` at 0.2, 0.55, 0.85 and `done()`, and confirm the overlay gets `lk-out` (the pill gets `lk-ready`). Create one and call `fail()`: confirm the message and a Try again button, and that `onRetry` runs. Screenshot two screens and check the colours come from the host variables.

## Pitfalls
- `parent` must be `position: relative`, or the overlay covers the wrong box.
- `done()` fades the overlay (pointer-events off) but leaves it in the DOM; call `destroy()` if you re-create often.
- `status-pill` never covers the app, so do not rely on it to block input.
- `spinner-ring` calls `done()` by itself after 8 s. Pass `failsafeMs: 0` to turn that off when loads can be long.
- Set variables before creating the loader; they are read once.

# Source (verbatim from the working kit; paste, do not rewrite)

````js
/* loading-screens.js : five themed loading screens, no dependencies.
   const l = LoaderKit.create('staged-progress', { title: 'My App', parent: el });
   l.set(0.4, 'Building roads...');  l.done();  l.fail('message');  l.destroy();
   options: title, subtitle, tip, accent, parent, failsafeMs, onDone, onRetry
   Theme: set any of --lk-bg, --lk-bg-2, --lk-glow, --lk-text, --lk-accent, --lk-track, --lk-panel, --lk-border, --lk-error, --lk-ok, --lk-font
   on :root (or on the parent element); anything not set keeps the screen's own look. */
(function () {
  const LIST = [
    { id: 'skyline-bar', name: 'Skyline sweep', from: 'Metropolis', accent: '#8fc0ff', desc: 'Dusk gradient, silhouette, wide title and a sweeping bar. No progress numbers needed.' },
    { id: 'staged-progress', name: 'Staged progress', from: 'CS2 City & Showroom', accent: '#58a6ff', desc: 'True progress bar with a status line naming the current build stage.' },
    { id: 'spinner-ring', name: 'Spinner ring', from: 'Stray', accent: '#ff7b00', desc: 'Black screen, one ring and a tracked caption. Fades itself out if the app stalls.' },
    { id: 'minimal-text', name: 'Minimal text', from: 'Cat Movement Lab', accent: '#4ef0ff', desc: 'A single centred line. The smallest possible loader.' },
    { id: 'status-pill', name: 'Status pill', from: 'StreetRift', accent: '#f59e0b', desc: 'No overlay. The scene stays visible while a corner pill reports what is loading.' }
  ];
  const CSS = `
.lk{position:absolute;inset:0;z-index:50;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:20px;box-sizing:border-box;color:var(--lk-text,#eef2f8);font:14px var(--lk-font,system-ui,sans-serif);transition:opacity .5s;overflow:hidden}
.lk.lk-out{opacity:0;pointer-events:none}
.lk h2{margin:0;font-size:clamp(22px,5vw,32px);letter-spacing:.18em;text-transform:uppercase;font-weight:600}
.lk p{margin:8px 0 0;opacity:.75;max-width:420px}
.lk-track{width:min(280px,70%);height:5px;background:var(--lk-track,rgba(255,255,255,.12));border-radius:9px;overflow:hidden;margin-top:16px}
.lk-fill{height:100%;width:0;background:var(--a);transition:width .2s}
.lk-skyline-bar{background:linear-gradient(var(--lk-bg,#0b1020),var(--lk-bg-2,#22365e) 70%,var(--lk-glow,#e9a56a))}
.lk-skyline-bar svg{position:absolute;left:0;bottom:0;width:100%;height:34%;fill:var(--lk-bg,#0b1020);opacity:.55}
.lk-skyline-bar>*:not(svg){position:relative}
.lk-skyline-bar .lk-fill{width:40%!important;animation:lk-sweep 1.1s infinite ease-in-out}
.lk-skyline-bar small{margin-top:18px;opacity:.6;max-width:280px}
@keyframes lk-sweep{from{transform:translateX(-100%)}to{transform:translateX(260%)}}
.lk-staged-progress{background:radial-gradient(circle at 50% 45%,var(--lk-bg-2,#111b2b),var(--lk-bg,#06090f) 75%)}
.lk-staged-progress h2{font-size:14px;letter-spacing:.14em;font-weight:700}
.lk-staged-progress p{color:var(--a);font-size:12px;opacity:1}
.lk-pct{font:12px ui-monospace,monospace;opacity:.55;margin-top:8px}
.lk-spinner-ring{background:var(--lk-bg,#050608)}
.lk-ring{width:44px;height:44px;border:3px solid color-mix(in srgb,var(--a) 22%,transparent);border-top-color:var(--a);border-radius:50%;animation:lk-spin .9s linear infinite;margin-bottom:16px}
.lk-spinner-ring p{color:var(--a);font-weight:700;font-size:12px;letter-spacing:.25em;text-transform:uppercase;opacity:1}
@keyframes lk-spin{to{transform:rotate(360deg)}}
.lk-minimal-text{background:var(--lk-bg,#0d0b1e);letter-spacing:.2em;text-transform:uppercase;color:var(--a)}
.lk-status-pill{inset:auto auto 14px 14px;flex-direction:row;gap:9px;padding:9px 14px;border-radius:99px;background:var(--lk-panel,rgba(15,23,42,.9));border:1px solid var(--lk-border,rgba(255,255,255,.12));text-align:left;font-size:12px;max-width:calc(100% - 28px)}
.lk-dot{flex:none;width:9px;height:9px;border-radius:50%;background:var(--a);animation:lk-pulse 1s infinite}
.lk-status-pill.lk-ready .lk-dot{background:var(--lk-ok,#22c55e);animation:none}
@keyframes lk-pulse{50%{opacity:.25}}
.lk-err{color:var(--lk-error,#ff7b72)!important;opacity:1!important}
.lk button{margin-top:16px;padding:7px 18px;border-radius:7px;border:1px solid var(--lk-error,#ff7b72);background:none;color:var(--lk-error,#ffb4ae);cursor:pointer;font:inherit;letter-spacing:normal;text-transform:none}
.lk-status-pill button{margin:0;padding:3px 10px}
@media(prefers-reduced-motion:reduce){.lk-ring,.lk-dot,.lk-skyline-bar .lk-fill{animation-duration:3s!important}}`;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  function skyline() {
    const ns = 'http://www.w3.org/2000/svg', s = document.createElementNS(ns, 'svg');
    s.setAttribute('viewBox', '0 0 400 100'); s.setAttribute('preserveAspectRatio', 'none');
    for (let x = 0, i = 0; x < 400; i++) {
      const w = 12 + (i * 7) % 17, h = 22 + (i * 37) % 72, r = document.createElementNS(ns, 'rect');
      r.setAttribute('x', x); r.setAttribute('y', 100 - h); r.setAttribute('width', w); r.setAttribute('height', h);
      s.appendChild(r); x += w + 2;
    }
    return s;
  }
  function create(id, o = {}) {
    const meta = LIST.find(l => l.id === id) || LIST[0]; id = meta.id;
    if (!document.getElementById('lk-css')) { const st = el('style', null, CSS); st.id = 'lk-css'; document.head.appendChild(st); }
    const root = el('div', 'lk lk-' + id), hostAccent = getComputedStyle(o.parent || document.body).getPropertyValue('--lk-accent').trim();
    root.style.setProperty('--a', o.accent || hostAccent || meta.accent);
    root.setAttribute('role', 'status');
    const title = o.title || 'Loading';
    let status, fill, pct, timer, finished = false;
    const bar = () => { const t = el('div', 'lk-track'); fill = el('div', 'lk-fill'); t.appendChild(fill); return t; };
    if (id === 'skyline-bar') {
      status = el('p', null, o.subtitle || 'Building the world…');
      root.append(skyline(), el('h2', null, title), status, bar(), el('small', null, o.tip || 'Drag to orbit once it opens.'));
    } else if (id === 'staged-progress') {
      status = el('p', null, o.subtitle || 'Initialising…'); pct = el('div', 'lk-pct', '0%');
      root.append(el('h2', null, title), status, bar(), pct);
    } else if (id === 'spinner-ring') {
      status = el('p', null, o.subtitle || 'Loading ' + title);
      root.append(el('div', 'lk-ring'), status);
    } else if (id === 'minimal-text') {
      status = el('div', null, o.subtitle || 'Loading ' + title + '…');
      root.append(status);
    } else {
      status = el('span', null, o.subtitle || 'Loading ' + title + '…');
      root.append(el('i', 'lk-dot'), status);
    }
    (o.parent || document.body).appendChild(root);
    const api = {
      el: root, meta,
      set(p, text) {
        if (finished) return;
        p = Math.max(0, Math.min(1, p));
        if (fill) fill.style.width = p * 100 + '%';
        if (pct) pct.textContent = Math.round(p * 100) + '%';
        if (text) status.textContent = text;
      },
      done(text) {
        if (finished) return; api.set(1, text); finished = true; clearTimeout(timer);
        if (id === 'status-pill') { root.classList.add('lk-ready'); status.textContent = text || title + ' ready'; }
        else root.classList.add('lk-out');
        setTimeout(() => o.onDone && o.onDone(), 500);
      },
      fail(message) {
        clearTimeout(timer); finished = true;
        root.classList.remove('lk-out');
        root.querySelectorAll('.lk-ring,.lk-track,.lk-pct,.lk-dot,small').forEach(n => n.remove());
        status.className = 'lk-err'; status.textContent = message || 'Could not load. Check the connection and try again.';
        const b = el('button', null, 'Try again'); b.onclick = () => (o.onRetry ? o.onRetry() : location.reload()); root.appendChild(b);
      },
      destroy() { clearTimeout(timer); root.remove(); }
    };
    const failsafe = o.failsafeMs != null ? o.failsafeMs : (id === 'spinner-ring' ? 8000 : 0);
    if (failsafe) timer = setTimeout(() => api.done(), failsafe);
    return api;
  }
  window.LoaderKit = { list: LIST, create };
})();
````
