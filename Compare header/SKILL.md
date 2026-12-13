---
name: compare-header
description: A generic, themed header for comparing options in a walk-through of stages: stage tabs, a "2 of 5 · Name" label with a one-line description, previous / next / auto-cycle, an optional per-stage extra button, a primary "Finish" button that moves to the next stage, and a "Copy my picks" button at the end. Use when someone needs to compare several designs, screens, loaders, layouts or whole apps in one page and tell Claude which they chose.
---

# Compare header

One header bar that turns a page into a comparison tool. The page is a list of **stages** (for example Loading screens, Studios, Main app). Each stage has **options** to flip through (◀ ▶, arrow keys, or Auto-cycle). The header shows which option is on screen and a line about it. Finish moves to the next stage; the last stage can copy the person's picks as text to paste into a chat. The kit knows nothing about what is being compared: each stage supplies a `show` function that draws its option into the page.

## Clone rule (read first)
The code in "Source" below is the working header. **Paste it verbatim into its own `<script>`; do not rewrite, restyle or "improve" it.** Writing it from this prose gives a look-alike that drifts (auto-cycle timing, keyboard handling, small-screen layout). To change the look, set the `--ch-*` variables in the host page. To change behaviour, change that one value in the pasted code and say so. You write only the stage list and each stage's `show`.

## Layout
- The header is a flex row inserted **before** the stage element. From left: stage tabs (`1 Name`, `2 Name`, with the current one outlined), an info block (bold label, dim description) that takes the spare width, then the controls: ◀ ▶, Auto-cycle, an optional stage button, Copy my picks (last stage only), and the primary Finish button.
- The page should be a flex column: `body { display: flex; flex-direction: column; height: 100% }`, the stage element `flex: 1; min-height: 0; position: relative`. Put `overflow: hidden` on the stage if it holds a canvas.
- Under 640 px the description is hidden and buttons tighten.

## API
```js
const h = CompareHeader.mount({
  stage,                 // element the stages draw into; the header is inserted before it
  stages: [
    { id: 'loader', name: 'Loading screens', finish: 'Finish → Layouts', autoSeconds: 4.5,
      options: [{ id, name, from, desc }, ...],
      show(option, ctx) { /* draw into ctx.stage */ return () => { /* optional cleanup */ }; },
      extra: { label: 'Show error state', run(ctx) { ... } } },
    { id: 'main', name: 'Main app', title: 'Your app',
      desc: picks => 'Your picks: ' + picks.loader + ' loader.',     // text or a function of the picks
      show(_, ctx) { /* options is absent: a plain final screen */ } }
  ],
  copy: true,            // show "Copy my picks" on the last stage
  start: 0               // first stage
});
h.go(i); h.cycle(1); h.picks(); h.summary(); h.destroy();
```
- `ctx` is `{ stage, index, picks, header }`; `picks` maps each stage id to its chosen option id, so a later stage can build on earlier picks.
- The stage element is emptied before every `show`, and the previous `show`'s cleanup runs first. Return a cleanup function for anything that needs tearing down (timers, canvases, listeners).
- Chosen options are remembered per stage, so coming back to a stage keeps the person's place.
- `h.summary()` is the pasteable text: one line per stage, `Stage name: Option name (option-id)`. Use the ids when telling Claude what to build.
- Auto-cycle advances every `autoSeconds` (default 5) while it is on; changing stage turns it off.
- Arrow keys cycle options unless focus is in an input, textarea or select.

## Theme: the header takes the host app's look
Set these on `:root`; anything unset keeps the dark default.

| Variable | Used for |
|---|---|
| `--ch-bar` | header background |
| `--ch-line` | borders |
| `--ch-fg` | text |
| `--ch-dim` | tabs and description |
| `--ch-accent` | primary button, current tab outline, focus ring |
| `--ch-on-accent` | text on the accent |
| `--ch-font`, `--ch-head-font` | body and label fonts |

Point them at the host's own variables: `--ch-bar: var(--surface); --ch-accent: var(--accent);`. Values are read live, so a theme switch needs nothing extra.

## Comparing whole apps
Each option's `show` may mount a whole mini-app into `ctx.stage` (a page, a canvas, an iframe) and return its cleanup. Keep the shared pieces (data, theme) outside the options so the comparison is fair, and give each option a `from` and a one-line `desc` so the label explains what is on screen.

## Verify (run it, do not assume)
Serve the page in headless Chromium (Playwright) and watch `pageerror` and console errors. Check: ◀ ▶ change the label ("2 of 3 · Name") and the stage content; Finish moves to the next stage and the last one reads "Start again"; ArrowRight cycles; Auto-cycle advances after `autoSeconds`; Copy my picks appears only on the last stage; a screenshot shows the header in the host's colours.

## Pitfalls
- The header is inserted before `stage`; if `stage` has no parent yet, mount fails.
- A stage with one option hides ◀ ▶ and Auto-cycle; a stage with none is treated as a final screen.
- `show` runs on every option change: keep it cheap, or cache what it builds.
- Copy needs a secure context and a user click; on failure the button says "Copy failed".
- Do not put the controls inside `stage`; the kit empties it on every change.

# Source (verbatim from the working header; paste, do not rewrite)

````js
/* compare-header.js : a themed header for comparing options and walking through stages, no dependencies.
   const h = CompareHeader.mount({ stage: mainEl, stages: [...], copy: true });
   The header is inserted before `stage`. Each stage is one step in the walk, and holds the options to compare at that step:
     { id, name, finish, autoSeconds, options: [{ id, name, from, desc }], show(option, ctx) -> optional cleanup(), extra: { label, run(ctx) } }
   A stage with no options is a plain final screen: give it desc (text or picks => text) and show(null, ctx).
   ctx = { stage: mainEl, index, picks: { stageId: optionId }, header }
   h.go(i)  h.cycle(+1|-1)  h.picks()  h.summary()  h.destroy()
   Theme: --ch-bar, --ch-line, --ch-fg, --ch-dim, --ch-accent, --ch-on-accent, --ch-font, --ch-head-font (set on :root; anything unset keeps the defaults). */
(function () {
  const CSS = `
.ch{flex:none;display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;padding:8px max(16px,env(safe-area-inset-right,0px)) 8px max(16px,env(safe-area-inset-left,0px));background:var(--ch-bar,#111b25);border-bottom:1px solid var(--ch-line,#243546);color:var(--ch-fg,#e8f1f8);font:13px/1.4 var(--ch-font,system-ui,sans-serif)}
.ch button{font:inherit;color:var(--ch-fg,#e8f1f8);background:none;border:1px solid var(--ch-line,#243546);border-radius:7px;padding:5px 11px;min-height:30px;cursor:pointer}
.ch button.primary,.ch button.on{background:var(--ch-accent,#5fd3b3);border-color:var(--ch-accent,#5fd3b3);color:var(--ch-on-accent,#05231c);font-weight:600}
.ch button:focus-visible{outline:2px solid var(--ch-accent,#5fd3b3);outline-offset:2px}
.ch nav,.ch-ctl{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.ch nav button{border-color:transparent;color:var(--ch-dim,#8ea6ba)}
.ch nav button[aria-current]{color:var(--ch-fg,#e8f1f8);border-color:var(--ch-accent,#5fd3b3)}
.ch-info{flex:1 1 230px;min-width:0}
.ch-info b{font:700 15px var(--ch-head-font,var(--ch-font,system-ui,sans-serif))}
.ch-info span{color:var(--ch-dim,#8ea6ba);display:block;font-size:12px}
.ch [hidden]{display:none!important}
@media(max-width:640px){.ch{gap:6px}.ch-info span{display:none}.ch button{padding:4px 8px}}`;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

  function mount(o) {
    if (!document.getElementById('ch-css')) { const s = el('style', null, CSS); s.id = 'ch-css'; document.head.appendChild(s); }
    const stages = o.stages, pick = stages.map(() => 0), last = stages.length - 1;
    let step = 0, cleanup = null, auto = false, autoT = 0;
    const header = el('header', 'ch'), nav = el('nav'), name = el('b'), desc = el('span'), info = el('div', 'ch-info');
    nav.setAttribute('aria-label', 'Stage'); info.setAttribute('aria-live', 'polite'); info.append(name, desc);
    const btn = (text, fn, cls) => { const b = el('button', cls, text); b.type = 'button'; b.onclick = fn; return b; };
    const navBtns = stages.map((s, i) => nav.appendChild(btn((i + 1) + ' ' + s.name, () => go(i))));
    const prev = btn('◀', () => cycle(-1)), next = btn('▶', () => cycle(1)), autoBtn = btn('Auto-cycle', () => { auto = !auto; autoT = 0; autoBtn.classList.toggle('on', auto); });
    const extra = btn('', () => { auto = false; autoBtn.classList.remove('on'); stages[step].extra.run(ctx()); });
    const copy = btn('Copy my picks', async () => { try { await navigator.clipboard.writeText(summary()); copy.textContent = 'Copied'; } catch (e) { copy.textContent = 'Copy failed'; } setTimeout(() => copy.textContent = 'Copy my picks', 1800); });
    const finish = btn('', () => go((step + 1) % stages.length), 'primary');
    prev.setAttribute('aria-label', 'Previous option'); next.setAttribute('aria-label', 'Next option');
    const ctl = el('div', 'ch-ctl'); ctl.append(prev, next, autoBtn, extra, copy, finish);
    header.append(nav, info, ctl); o.stage.before(header);

    const picks = () => Object.fromEntries(stages.map((s, i) => [s.id, s.options ? s.options[pick[i]].id : null]).filter(p => p[1]));
    const ctx = () => ({ stage: o.stage, index: pick[step], picks: picks(), header });
    const summary = () => stages.filter(s => s.options).map((s, i) => { const p = s.options[pick[stages.indexOf(s)]]; return s.name + ': ' + p.name + ' (' + p.id + ')'; }).join('\n');

    function show() {
      if (cleanup) { try { cleanup(); } catch (e) {} cleanup = null; }
      o.stage.replaceChildren();
      const s = stages[step], opts = s.options, opt = opts ? opts[pick[step]] : null;
      navBtns.forEach((b, i) => i === step ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current'));
      [prev, next, autoBtn].forEach(b => b.hidden = !opts || opts.length < 2);
      extra.hidden = !s.extra; if (s.extra) extra.textContent = s.extra.label;
      copy.hidden = !(o.copy && step === last); finish.textContent = s.finish || (step === last ? 'Start again' : 'Next →');
      if (opt) { name.textContent = (pick[step] + 1) + ' of ' + opts.length + ' · ' + opt.name; desc.textContent = (opt.from ? 'From ' + opt.from + '. ' : '') + (opt.desc || ''); }
      else { name.textContent = s.title || s.name; desc.textContent = typeof s.desc === 'function' ? s.desc(picks()) : (s.desc || ''); }
      cleanup = s.show ? s.show(opt, ctx()) || null : null;
    }
    function go(i) { step = i; auto = false; autoT = 0; autoBtn.classList.remove('on'); show(); }
    function cycle(d) { const n = stages[step].options; if (!n) return; autoT = 0; pick[step] = (pick[step] + d + n.length) % n.length; show(); }
    const timer = setInterval(() => { if (!auto) return; autoT += 0.25; if (autoT > (stages[step].autoSeconds || 5)) cycle(1); }, 250);
    const key = e => { if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return; if (e.key === 'ArrowLeft') cycle(-1); if (e.key === 'ArrowRight') cycle(1); };
    addEventListener('keydown', key);
    go(o.start || 0);
    return { go, cycle, picks, summary, header,
      destroy() { clearInterval(timer); removeEventListener('keydown', key); if (cleanup) cleanup(); header.remove(); } };
  }
  window.CompareHeader = { mount };
})();
````
