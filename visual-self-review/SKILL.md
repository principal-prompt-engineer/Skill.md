---
name: visual-self-review
description: Lets Claude check its own visual work by rendering it in headless Chromium, using the same technology as the app itself (three.js is viewed in three.js), and looking at the screenshots. Claude offers the review with one short question first, unless the user already asked for a check or set a standing preference. Use whenever Claude has built or changed anything that is seen rather than only run (HTML/CSS pages, canvas, WebGL/three.js, SVG, animations, UI layouts, charts, 3D models), and whenever the user says things like "check it", "look at it", "does it look right", "review it", "verify", "test it", "preview it", "make sure it works", "it looks wrong/broken/off/weird", "fix what I flagged", or attaches a screenshot or flagged frame of a problem. Also use when the user reminds Claude that it can see the rendered result. Picks a review level (smoke, targeted, sweep) so tokens are not wasted on renders that are not needed.
---

# Visual self-review

You can see your work: render it, look at it, then judge it. Never ask the user to describe what it looks like and never say you can't see it. Offer the review with one short question first (see "Asking first"), unless the user has already asked for a check or set a standing preference. Pick the cheapest review level that answers the question.

## Asking first

- The user asked ("check it", "does it look right", "fix what I flagged", a screenshot of a problem): that is already a yes. Don't ask; do it at the level the request implies.
- I made a visual change and nobody mentioned checking: ask once, in one line, with the levels as choices and a recommendation, e.g. "Want me to check this in Chromium? Quick load test (~30 s, recommended), zoomed check of the changed area (1-2 min), or a full sweep (several minutes)?" Use tappable options if the chat offers them.
- Non-visual edits: don't ask and don't render.
- Standing preference: if the user says "always check", stop asking and choose the level yourself; if they say "don't", stop offering. Record it in the project's plan comment (or the user's preferences) and follow it later. Only the user changes it.
- Ask again only if the situation changes a lot (a much larger change, or a sweep across many variants).
- If the user declines, end with one line saying the result was not visually verified.

## When a review applies

A review applies after any change whose result is visual, and whenever asked. Typical triggers:
- "check / look at / review / verify / test / preview it", "does it look right", "make sure it works"
- "it looks wrong / broken / off / weird / floating / cut off / overlapping"
- "fix X" where X is something seen (a flagged frame, a screenshot, a layout bug, a model glitch)
- "you can see it, use Chromium" or any reminder that you can render
- You have just edited rendering, layout, geometry, colours, animation or camera code

Skip rendering (level 0) for edits with no visual effect: pure logic, comments, docs, renamed variables, copy changes the user can read in the diff. Skip all review if the user says to.

## Review levels (start low, escalate only if needed)

**Level 0: static check.** Parse or syntax-check the file (for HTML, run each script block through `node -e "new Function(src)"`). No screenshots.

**Level 1: smoke test (default level offered).** Load the page, collect page errors and console errors, take one screenshot at DPR 1. Answers: does it load, is anything obviously broken.

**Level 2: targeted check (default when fixing a reported problem).** Put the page in the exact state of the problem (time, scrub position, clip, camera angle, viewport, data). Capture the affected area, cropped and zoomed (DPR 2 to 3). Compare with the original file at the same state and angle. Once per task, also check the rest or closed state of whatever geometry you touched, since fixes often break a neighbour.

**Level 3: sweep.** Several states, angles or variants (every breed, theme, breakpoint, key frame). Only when the user asks to check everything, when you changed shared code that many variants use, or before delivering a large change. Combine the shots into one contact sheet (PIL montage) and view that, instead of viewing many separate images.

Rules to save tokens:
- Start at the lowest level that can answer the question. Move up only when the lower level leaves it unclear.
- Don't re-render unchanged states. Don't view an image you don't need to judge.
- At level 2, view at most about two images per round (usually before/after or open/closed).
- Lower DPR and viewport size make renders faster; crop for detail rather than rendering huge.
- Stop as soon as the question is answered.

## Match the app's technology

Render with the same technology the app uses, so what you see is what the user sees. Never substitute a stand-in (a Python 3D plot, matplotlib, a hand-made 2D projection, a different library or version).
- three.js app: view it in three.js, in headless Chromium with WebGL (software GL), using the same pinned three.js version the app loads.
- Canvas 2D, SVG, CSS, React, Vue, D3, Babylon, Pixi and so on: run the real app in the browser with its own libraries.
- Run the user's actual file or project (served or opened as is), drive it through its own UI and state, and capture it there.
- If the exact library or version can't be loaded, get that exact version locally (npm pack) and route the request to it. If it truly can't be done, say so plainly and don't silently swap in something else.

## How to render (best method)

1. Check tooling first: `python3 -c "import playwright"` and a quick `chromium.launch()`. Use headless Chromium via Playwright.
2. WebGL/three.js needs software GL: launch args `--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`.
3. Open local files with `file://`. If the page loads a library from a CDN that the sandbox can't reach, install the same pinned version with `npm pack <pkg>@<version>`, then use `page.route()` to serve the local file for that URL.
4. Wait for a real ready signal (a loading element hidden, a global set, a selector present), then about 1 second. Capture `pageerror` and `console` errors from the start.
5. Drive state through the page's own UI where possible: click buttons by role/name, set range inputs and dispatch an `input` event, drag the mouse to orbit and use the wheel to zoom. Pause playing animations before capturing.
6. Turn off debug overlays (skeleton, wireframe, labels, loading text) that would hide what you're judging. Keep the mouse off the subject so hover highlights don't tint it.
7. Capture with `page.screenshot(clip=...)`, not `locator.screenshot()`, which can hang on a busy canvas waiting for it to be "stable". Give heavy renders a long timeout (up to a few minutes under software GL).
8. Write the helper once per session as a small parameterised script (file, state, crop, DPR, output name). Save images to a scratch folder and look at them with the image `view` tool.
9. If the project file has a plan or notes comment with a render recipe, follow it. Update it if you learned something new (the scripts in /tmp do not survive between chats).

## Judging what you see

- Say what you see against the specific question ("jaw is now attached and furred; tongue visible"), not generalities.
- Compare with the original at the same frame and angle. Look for regressions, not only the fixed thing.
- Name defects you still see, even small ones. Fix them or list them; don't call it done.
- Never claim something was verified unless you rendered it. End with one short line each for what you checked (and at which level) and what you did not check.
