---
name: part-inspector-studio
description: Add a model and animation studio with a part inspector to a three.js (r128) app, in the app's own theme. Hover colours a component, click selects it and flags the frame with notes; includes a view cube with a clickable compass ring, a scrub bar, skeleton and wireframe toggles, Export zip and Send to Claude, and a separate corner "Scene zip" button for the host app's main scene page that downloads renders of that scene. Use when an app needs a way to review 3D models or animations and send annotated renders to Claude, or one-tap zips of the main scene for debugging.
---

# Part inspector studio

One three.js studio that sits over the app's canvas. The reviewer picks a model and animation, hovers parts to colour them, clicks parts to select them, writes a note per part, and flags the frame. The studio exports a zip of renders (views sheet, animation sheets, flagged frames with their notes) or sends the same pack straight to Claude. On the host app's main scene page, a **Scene zip** corner button (same look as Export) does the same for that scene. It lives on the scene page only, not inside the studio.

## Clone rule (read first)
The code in "Source" below is the working studio. **Paste it verbatim into its own `<script>`; do not rewrite, restyle or "improve" it.** Writing it from this prose gives a look-alike that drifts (picking, framing, the cube maths, zip layout). To change a look, change the `--sk-*` variables in the host page (see Theme). To change behaviour, change that one value in the pasted code and say so. You write only the glue: the items, the host scene and the mount call.

## Theme: the studio takes the host app's look
Nothing in the kit is fixed to one palette. At mount it reads these custom properties from the container (so set them on `:root` or on the container), then falls back to the `theme` option, then to the built-in dark defaults. Point them at the host's own variables so the two never drift:

| Variable | Used for | Default |
|---|---|---|
| `--sk-panel` | panel backgrounds (may be translucent) | `rgba(14,19,26,.93)` |
| `--sk-button` | buttons, inputs, cube faces | `#1b2430` |
| `--sk-border` | panel and button borders, floor grid | `#324052` |
| `--sk-accent` | selected buttons, flag button, cube highlight, ring | `#4cc9f0` |
| `--sk-on-accent` | text on the accent | `#04131a` |
| `--sk-text` | all text, cube labels | `#eef1f7` |
| `--sk-stage-top`, `--sk-stage-bottom` | 3D backdrop gradient | `#10161d`, `#34424f` |
| `--sk-floor`, `--sk-ring` | turntable disc and its ring | `#2a3440`, `#8fa3b8` |
| `--sk-font` | UI font stack | `system-ui,sans-serif` |

Example (host theme in, studio follows): `--sk-accent: var(--accent); --sk-panel: color-mix(in srgb, var(--bar) 94%, transparent); --sk-text: var(--fg);`. Colours may be hex, rgb() or hsl(). The same keys (without `--sk-`, camel-cased: `onAccent`, `stageTop`) can be passed as `mount({ theme })`. The values are read once at mount, so if the host switches theme, destroy and mount again. Component colours (the per-part rainbow) are functional and are not themed.

## Layout
- The studio fills its `container` (position: relative, with a real height). It adds an absolutely positioned overlay with pointer-events only on its panels.
- **Left:** model select, animation buttons, the parts list. **Right:** the flag panel (a note box per selected part, a whole-frame note, **Flag this frame**, Show skeleton, Wireframe, Colour all parts, the flagged frames list with Copy as text). **Bottom:** the scrub bar with Play/Pause and the time readout.
- **View cube** floats over the 3D view with no panel, just left of the right panel (top-left on narrow screens). Faces, edges and corners click to a view; drag to orbit; a small round reset icon sits in its top-right corner. Under the cube is a ring of eight clickable segments (Front, Front Left, Left, Back Left, Back, Back Right, Right, Front Right; letters F L B R). Clicking a segment turns to that side and keeps the tilt; dragging the ring turns left and right only. Faces are named from the model's own point of view (its front faces +Z). No hover text.
- **Corner button** (bottom right): **⤓ Export**. It opens a small menu: choose Models (none, this, all, models with flags) and Flags (none, this, all), then **Export zip** or **Send to Claude**. Models also offers **Models with flags**: it renders only the models that have flagged frames and includes all their flags.
- Below 720 px wide the canvas takes the top 54% and the panels scroll underneath.

## API
```js
const studio = StudioKit.mount({
  container,            // element the studio fills
  renderer,             // your WebGLRenderer; the studio renders its own stage scene with it
  items,                // [{ id, name, group, spec, tints, build(THREE) -> { object, clips } }]
  theme,                // optional colour overrides, see Theme
  onExit,               // optional, adds an "Exit studio" button
  storageKey            // optional fixed name for saved flags and ratings; the default is unique per page
});
studio.frame(dt); studio.resize(); studio.select(i); studio.destroy();
```
Call `studio.frame(dt)` from your animation loop while the studio is open (and render your own scene while it is closed). Call `studio.resize()` when the container changes size. `destroy()` removes everything it added and releases the cube's GL context.

**Items.** `build(THREE)` returns `{ object, clips: [{ id, name, duration, pose(t) }] }`. `pose(t)` sets the transforms it moves for time `t`; the kit restores every node to its built transform first. Name components with `obj.userData.part = 'Left ear'` (covers the object's children); unnamed meshes become "Part 1, Part 2 ...". Mark joints with `userData.joint = 'name'` for the skeleton view. Glows (transparent, no depth write) are not pickable.

**Scene zip (host scene page).** Show it while the host's own scene is on screen, and remove it when the studio opens:
```js
const zipBtn = StudioKit.sceneButton({ container, renderer, scene: sceneCfg, onDone: resize });  // later: zipBtn.destroy()
```
`scene` is `{ scene, camera, views: [{ name, pos: [x,y,z], target: [x,y,z] }], animate(t), duration, time, name }`, or a function returning one (so `time` is current when pressed). The zip holds `views/` (the current view plus each named camera), `views-sheet.png`, `anim/` (12 frames from the first view) with `anim-sheet.png`, `info.json` (viewport, pixel ratio, render stats, page errors) and `README.txt`. `animate(t)` must pose the scene for time `t`; it is called again with `time` afterwards so the scene is left as it was. The same call is available for the host's own menu or toolbar: `StudioKit.sceneZip({ renderer, progress, ...cfg })` resolves to the number of files and rejects with `code: 'declined'` if the viewer cancels the save. Use one button: the corner one on the scene page. Do not add a second "download scene zip" elsewhere.

## Saving and sending
- **Export zip** and **Scene zip** save through `window.claude.use('downloads')` when it exists, else a normal download link. On a published artifact declare `capabilities: { downloads: true }`.
- **Send to Claude** uploads every file as an asset and writes one `reviews/latest` db document listing them. It needs `capabilities: { assets: {}, db: {} }` and an editor viewing the page; otherwise it says so in the corner message and does nothing. After sending, the user tells Claude "I sent the review pack" and Claude reads the document and the assets. Scene zip downloads only.
- Flags and ratings live in `localStorage` under `<storageKey>:flags` and `<storageKey>:feedback` (try/catch wrapped, so a blocked store only loses persistence). The default key is `studio-kit:` plus the page's origin and path, so apps opened as local files do not share flags. Moving or renaming the HTML file changes the key; pass an explicit `storageKey` if the file will move. Flags saved by older versions are under the single shared key `studio-kit-flags` and do not carry over automatically.

## Host glue (about forty lines)
1. A `<script src>` for three r128 (`https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`), then the pasted kit.
2. A renderer with `shadowMap.enabled`, `PCFSoftShadowMap` and `outputEncoding = sRGBEncoding`, appended to the container the studio will fill. Canvas CSS: `display:block; position:absolute; left:0; top:0; touch-action:none`.
3. The host's `--sk-*` variables (see Theme).
4. One config function for the host scene, passed to `StudioKit.sceneButton` while the scene page is showing.
5. An animation loop that calls `studio.frame(dt)` while open and renders the host scene otherwise; a `ResizeObserver` that calls `studio.resize()` or resizes the renderer.
6. When switching between the host scene and the studio, `destroy()` the studio (or the scene button) and mount the other; both share the one renderer.

## Verify (run it, do not assume)
Install three@0.128.0 with npm, serve it to headless Chromium by routing the CDN URL to `node_modules/three/build/three.min.js` (Playwright, `--use-gl=swiftshader --enable-unsafe-swiftshader`), and watch `pageerror` and console errors. Then: confirm the scene page shows the Scene zip corner button and the studio shows only Export; press Scene zip and expect a `.zip` download; open Export and see Export zip and Send to Claude; hover and click a part; click a cube face and a ring segment; screenshot and check the panels use the host's colours, including the note box and the cube.

## Pitfalls
- `renderer.domElement` must be inside the container before `mount`, and the container needs a height.
- The studio resizes the shared renderer for exports and restores it afterwards. Do not render the host scene from another loop while an export is running (`studio.frame` already pauses itself).
- A published page ignores `alert()`; the kit reports problems in its corner message and never calls it.
- Theme values are read at mount. A theme change needs a remount.
- The cube canvas is 132x126 with the camera far enough back to keep the ring and its letters inside at every tilt; if you change the ring size, keep the farthest ring or letter point within about 1.55 of the cube centre for camera distance 5.5. The kit imports nothing and needs only global `THREE`. Do not add `OrbitControls`.
- Item `build()` must create fresh geometry and materials on every call (the kit calls it once per item and caches the result).
- Saved flags are keyed by the page's origin and path. Two different apps never share flags, but moving or renaming one app's HTML file orphans its flags under the old key unless `storageKey` is set.

# Source (verbatim from the working studio, with the per-page storage key; paste, do not rewrite)

````js
/* part-inspector-studio.js : a model and animation studio with a part inspector, a view cube, flagged frames,
   a zip of renders (Export zip / Send to Claude) and an optional Scene zip button for the host app's own scene.
   Needs global THREE (r128 UMD). No other dependencies.

   Item:  { id, name, group, spec, tints:['#hex'], build(THREE) -> { object, clips:[{id,name,group,duration,pose(t)}] } }
          pose(t) moves parts for time t seconds; the kit restores every node to its built transform first.
          Mark joints with obj.userData.joint = 'name' (skeleton view), tintable materials with material.userData.tint = true,
          and name components with obj.userData.part = 'Left ear' (covers its children).

   const s = StudioKit.mount({ container, renderer, items, onExit, theme, storageKey });  s.frame(dt); s.resize(); s.destroy();
     theme  optional { panel, button, border, accent, onAccent, text, stageTop, stageBottom, floor, ring } (any CSS colour);
            anything left out is read from the host page's --sk-* custom properties, then from the built-in defaults.
     storageKey  optional name for saved flags and ratings; defaults to the page's own origin and path, so each app keeps its own.
   On the host app's own scene page (not inside the studio):
   const b = StudioKit.sceneButton({ container, renderer, scene, theme, onDone });  b.destroy();
     scene  a function or object { scene, camera, views:[{name,pos,target}], animate(t), duration, time, name }; adds a corner
            "Scene zip" button in the same style as the studio's Export button. onDone() runs after the zip (resize your renderer there).
   StudioKit.sceneZip({ renderer, scene, camera, views, animate, duration, time, name, progress })  // the call behind the button; use it from a menu instead if you prefer
*/
(function () {
  const STYLES = [
    { id: 'part-inspector', name: 'Part inspector', from: 'your request', desc: 'Hover to colour a component, click to select it, then flag the frame with a note.' }
  ];

  /* ---------- errors are recorded so the zip can carry them ---------- */
  const errors = [];
  addEventListener('error', e => errors.push(String(e.message)));
  addEventListener('unhandledrejection', e => errors.push(String(e.reason && e.reason.message || e.reason)));

  /* ---------- ZIP (stored, no compression) and save ---------- */
  const CRC = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  function zip(files) {
    const enc = new TextEncoder(), parts = [], cen = [], now = new Date();
    const tm = (now.getHours() << 11) | (now.getMinutes() << 5) | (now.getSeconds() >> 1);
    const dt = ((now.getFullYear() - 1980) << 9) | ((now.getMonth() + 1) << 5) | now.getDate();
    let off = 0;
    for (const f of files) {
      const name = enc.encode(f.name), data = typeof f.data === 'string' ? enc.encode(f.data) : f.data;
      let c = 0xffffffff;
      for (let i = 0; i < data.length; i++) c = CRC[(c ^ data[i]) & 255] ^ (c >>> 8);
      c = (c ^ 0xffffffff) >>> 0;
      const head = (sig, size, o) => {
        const b = new Uint8Array(size), v = new DataView(b.buffer);
        v.setUint32(0, sig, true); v.setUint16(o, 20, true); v.setUint16(o + 2, 0x800, true);
        v.setUint16(o + 6, tm, true); v.setUint16(o + 8, dt, true); v.setUint32(o + 10, c, true);
        v.setUint32(o + 14, data.length, true); v.setUint32(o + 18, data.length, true); v.setUint16(o + 22, name.length, true);
        return [b, v];
      };
      parts.push(head(0x04034b50, 30, 4)[0], name, data);
      const [e, ev] = head(0x02014b50, 46, 6);
      ev.setUint16(4, 20, true); ev.setUint32(42, off, true);
      cen.push(e, name); off += 30 + name.length + data.length;
    }
    const size = cen.reduce((a, b) => a + b.length, 0), end = new Uint8Array(22), v = new DataView(end.buffer);
    v.setUint32(0, 0x06054b50, true); v.setUint16(8, files.length, true); v.setUint16(10, files.length, true);
    v.setUint32(12, size, true); v.setUint32(16, off, true);
    return new Blob([...parts, ...cen, end], { type: 'application/zip' });
  }
  /* Inside a claude.ai artifact the page must use the downloads capability; a local file uses a link. */
  async function save(filename, data) {
    if (window.claude && window.claude.use) {
      const dl = await window.claude.use('downloads');
      if (dl) return dl.save({ filename, data });
    }
    const a = document.createElement('a'), url = URL.createObjectURL(data);
    a.href = url; a.download = filename; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }
  /* Send the pack to Claude: each file becomes an asset and one db document lists them (needs the assets and db capabilities). */
  async function sendToClaude(files, progress, meta) {
    let as = null, db = null;
    try { as = window.claude && await window.claude.use('assets'); db = window.claude && await window.claude.use('db'); } catch (e) {}
    if (!as || !db) return 'Sending needs editor access to this artifact (open it from your own Claude account)';
    const MIME = { png: 'image/png', jpg: 'image/jpeg', json: 'application/json', md: 'text/markdown', txt: 'text/plain' }, list = [];
    for (let i = 0; i < files.length; i++) {
      const f = files[i], type = MIME[f.name.split('.').pop()] || 'text/plain';
      progress('Uploading ' + (i + 1) + ' / ' + files.length);
      const r = await as.upload(new Blob([f.data], { type }));
      list.push({ name: f.name, id: r.id, type });
    }
    await db.doc('reviews/latest').set({ at: new Date().toISOString(), ...meta, count: list.length, files: list });
    return 'Sent ' + list.length + ' files. Now tell Claude: "I sent the review pack"';
  }
  const bytes = canvas => Uint8Array.from(atob(canvas.toDataURL('image/png').split(',')[1]), c => c.charCodeAt(0));
  const tick = () => new Promise(r => setTimeout(r, 0));
  const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const stamp = () => new Date().toISOString().slice(0, 16).replace(/[-:T]/g, '');

  function sheet(title, cells, cols, w, h) {
    const c = document.createElement('canvas'), rows = Math.ceil(cells.length / cols);
    c.width = cols * w; c.height = rows * h + 34;
    const x = c.getContext('2d');
    x.fillStyle = '#11151c'; x.fillRect(0, 0, c.width, c.height);
    x.fillStyle = '#fff'; x.font = 'bold 18px system-ui,sans-serif'; x.fillText(title, 10, 23);
    x.font = '13px ui-monospace,monospace';
    cells.forEach((cell, i) => {
      const px = (i % cols) * w, py = 34 + Math.floor(i / cols) * h;
      x.drawImage(cell.canvas, px, py, w, h);
      x.fillStyle = 'rgba(0,0,0,.65)'; x.fillRect(px, py, x.measureText(cell.label).width + 14, 21);
      x.fillStyle = '#fff'; x.fillText(cell.label, px + 7, py + 15);
    });
    return bytes(c);
  }
  /* Render at a fixed size, copy to a 2D canvas, then put the renderer back. */
  function makeShooter(renderer, w, h) {
    const size = renderer.getSize(new THREE.Vector2()), ratio = renderer.getPixelRatio();
    const cam = new THREE.PerspectiveCamera(35, w / h, 0.05, 2000);
    renderer.setPixelRatio(1); renderer.setSize(w, h, false);
    return {
      cam,
      shot(scene, camera) {
        renderer.render(scene, camera || cam);
        const c = document.createElement('canvas'); c.width = w; c.height = h;
        c.getContext('2d').drawImage(renderer.domElement, 0, 0, w, h);
        return c;
      },
      restore() { renderer.setPixelRatio(ratio); renderer.setSize(size.x, size.y, false); }
    };
  }

  const VIEWS = [['front', 0, 6], ['back', 180, 6], ['left', 90, 6], ['right', -90, 6], ['front-3q', 40, 22], ['rear-3q', 140, 22], ['top', 0, 89.9], ['low-3q', 40, -4], ['bottom', 0, -89.9]];
  function orbit(cam, target, yaw, pitch, dist) {
    const a = yaw * Math.PI / 180, e = pitch * Math.PI / 180;
    cam.position.set(target.x + dist * Math.sin(a) * Math.cos(e), target.y + dist * Math.sin(e), target.z + dist * Math.cos(a) * Math.cos(e));
    cam.lookAt(target);
  }

  /* ---------- a loaded model ---------- */
  function load(item) {
    const built = item.build(THREE), object = built.object, rest = [];
    const clips = built.clips && built.clips.length ? built.clips : [{ id: 'static', name: 'Static', duration: 1, pose() {} }];
    object.traverse(o => {
      rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]);
      if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
    });
    const pose = (clip, t) => {
      for (const [o, p, q, s] of rest) { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); }
      clip.pose(t); object.updateMatrixWorld(true);
    };
    /* frame on the union of every clip so jumps and swings stay in shot */
    const box = new THREE.Box3();
    for (const c of clips) for (let i = 0; i < 6; i++) { pose(c, c.duration * i / 6); box.expandByObject(object); }
    const center = box.getCenter(new THREE.Vector3()), dim = box.getSize(new THREE.Vector3());
    let tris = 0, meshes = 0;
    object.traverse(o => { if (o.isMesh) { meshes++; const g = o.geometry; tris += (g.index ? g.index.count : g.attributes.position.count) / 3; } });
    pose(clips[0], 0);
    return { item, object, clips, pose, center, dim, radius: Math.max(dim.length() / 2, 0.5),
      info: { name: item.name, meshes, triangles: Math.round(tris), size: { x: +dim.x.toFixed(2), y: +dim.y.toFixed(2), z: +dim.z.toFixed(2) }, clips: clips.map(c => ({ id: c.id, name: c.name, seconds: c.duration })) } };
  }

  /* ---------- theme: option, then the page's --sk-* custom properties, then these defaults ---------- */
  const THEME_VARS = { panel: '--sk-panel', button: '--sk-button', border: '--sk-border', accent: '--sk-accent', onAccent: '--sk-on-accent', text: '--sk-text',
    stageTop: '--sk-stage-top', stageBottom: '--sk-stage-bottom', floor: '--sk-floor', ring: '--sk-ring' };
  const THEME_DEFAULT = { panel: 'rgba(14,19,26,.93)', button: '#1b2430', border: '#324052', accent: '#4cc9f0', onAccent: '#04131a', text: '#eef1f7',
    stageTop: '#10161d', stageBottom: '#34424f', floor: '#2a3440', ring: '#8fa3b8' };
  function themeFor(container, given) {
    const cs = getComputedStyle(container), t = { ...THEME_DEFAULT };
    for (const key in THEME_VARS) { const v = cs.getPropertyValue(THEME_VARS[key]).trim(); if (v) t[key] = v; }
    return Object.assign(t, given);
  }

  /* ---------- stage look ---------- */
  const lin = hex => new THREE.Color(hex).convertSRGBToLinear();
  function makeStage(T) {
    const L = { bg: [T.stageTop, T.stageBottom], floor: T.floor, ring: T.ring, grid: true, key: 0xffffff, sky: 0xdde8ff, ground: 0x3a3f48 }, scene = new THREE.Scene();
    const c = document.createElement('canvas'); c.width = 4; c.height = 256;
    const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, L.bg[0]); g.addColorStop(1, L.bg[1]); x.fillStyle = g; x.fillRect(0, 0, 4, 256);
    scene.background = new THREE.CanvasTexture(c); scene.background.encoding = THREE.sRGBEncoding;
    const hemi = new THREE.HemisphereLight(lin(L.sky), lin(L.ground), 0.75);
    const key = new THREE.DirectionalLight(lin(L.key), 1.0);
    key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.02;
    const fill = new THREE.DirectionalLight(lin(L.rim || 0xbfd4ff), L.rim ? 1.1 : 0.3); fill.position.set(-6, 4, -7);
    scene.add(hemi, key, key.target, fill);
    const floor = new THREE.Group(); scene.add(floor);
    const mat = (color, basic) => basic ? new THREE.MeshBasicMaterial({ color: lin(color), side: THREE.DoubleSide }) : new THREE.MeshStandardMaterial({ color: lin(color), roughness: 0.85 });
    const belly = new THREE.DirectionalLight(lin(0xffffff), 0.7); belly.position.set(2, -6, 3); belly.visible = false; scene.add(belly);
    let angle = 35;
    const st = {
      scene, key, hemi,
      under(pitch) { const below = pitch < -10; floor.visible = !below; belly.visible = below; },
      fit(model) {
        floor.clear();
        const r = L.big ? model.radius * 30 : Math.max(model.dim.x, model.dim.z) * 0.62 + 0.3, th = model.radius * 0.07;
        const disc = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.04, th, 64), mat(L.floor)); disc.position.y = -th / 2 - 0.001; disc.receiveShadow = true; floor.add(disc);
        if (L.ring) { const ring = new THREE.Mesh(new THREE.RingGeometry(r * 0.92, r * 0.95, 64), mat(L.ring, true)); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.004; floor.add(ring); }
        if (L.grid) { const gr = new THREE.GridHelper(r * 5, 20, lin(T.ring), lin(T.border)); gr.position.y = -th; floor.add(gr); }
        const s = key.shadow.camera, d = model.radius * 1.8;
        s.left = s.bottom = -d; s.right = s.top = d; s.near = 0.1; s.far = model.radius * 12; s.updateProjectionMatrix();
        st.model = model; st.angle(angle);
      },
      angle(deg) {
        angle = deg;
        const m = st.model, a = deg * Math.PI / 180, d = m.radius * 4;
        key.position.set(m.center.x + Math.sin(a) * d, d * 1.1, m.center.z + Math.cos(a) * d); key.target.position.copy(m.center);
      }
    };
    return st;
  }

  /* ---------- components ---------- */
  function partsOf(model) {
    if (model.parts) return model.parts;
    const parts = new Map();
    let n = 0;
    model.object.traverse(m => {
      if (!m.isMesh || (m.material.transparent && !m.material.depthWrite)) return;   // glows cannot be picked
      let o = m; while (o && o !== model.object && !o.userData.part) o = o.parent;
      const name = (o && o.userData.part) || m.name || 'Part ' + (++n);
      if (!parts.has(name)) parts.set(name, { name, meshes: [], color: '#' + new THREE.Color().setHSL((parts.size * 0.381966) % 1, 0.85, 0.55).getHexString() });
      m.userData.partName = name; m.userData.orig = m.material; parts.get(name).meshes.push(m);
    });
    return (model.parts = parts);
  }
  /* state(name) returns 0 (original), 1 (component colour) or 2 (selected) */
  function paint(model, state, wire) {
    for (const p of partsOf(model).values()) {
      const level = state(p.name);
      if (level && !p.mats) p.mats = [1, 2].map(k => new THREE.MeshStandardMaterial({ color: lin(p.color), emissive: lin(p.color).multiplyScalar(k === 2 ? 0.55 : 0.2), roughness: 0.6 }));
      for (const m of p.meshes) { m.material = level ? p.mats[level - 1] : m.userData.orig; m.material.wireframe = wire; }
    }
  }
  /* returns a taller copy with the text under the picture, so notes never cover the model */
  function caption(canvas, lines) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), font = '14px system-ui,sans-serif';
    x.font = font;
    const out = [];
    for (const line of lines) { let cur = ''; for (const w of line.split(/\s+/)) { if (cur && x.measureText(cur + ' ' + w).width > canvas.width - 20) { out.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; } out.push(cur); }
    c.width = canvas.width; c.height = canvas.height + out.length * 19 + 14;
    x.fillStyle = '#0b0e13'; x.fillRect(0, 0, c.width, c.height); x.drawImage(canvas, 0, 0);
    x.font = font; x.fillStyle = '#fff'; out.forEach((t, i) => x.fillText(t, 10, canvas.height + 22 + i * 19));
    return c;
  }
  const flagHead = (f, i) => (i + 1) + '. ' + f.model + ' · ' + f.clip + ' at ' + f.t.toFixed(2) + ' s';
  const flagLines = (f, i) => [flagHead(f, i), ...f.parts.map(p => p + ': ' + ((f.partNotes || {})[p] || 'no note')),
    ...(f.note ? ['Whole frame: ' + f.note] : [])];
  const flagText = (f, i) => flagLines(f, i).join('\n   ');

  /* ---------- view cube (faces are named from the model's own point of view) ---------- */
  const FACES = [['Left', 1, 0, 0], ['Right', -1, 0, 0], ['Top', 0, 1, 0], ['Bottom', 0, -1, 0], ['Front', 0, 0, 1], ['Back', 0, 0, -1]];
  /* the ring under the cube is eight clickable segments; a click turns the view to that side and keeps the tilt */
  const RING = ['Front', 'Front Left', 'Left', 'Back Left', 'Back', 'Back Right', 'Right', 'Front Right'];
  function viewCube(onSnap, onDrag, onYaw, T) {
    const col = v => new THREE.Color(v), acc = col(T.accent), hot = col(T.accent).lerp(col('#ffffff'), 0.45), base = col(T.button).getStyle(), front = col(T.button).lerp(acc, 0.28).getStyle();
    const W = 132, H = 126, canvas = document.createElement('canvas'); canvas.className = 'sk-cube'; canvas.tabIndex = 0;
    canvas.setAttribute('aria-label', 'View cube. Click a face, edge, corner or ring segment to look from there. Drag or use arrow keys to orbit.');
    const gl = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.setSize(W, H, false); gl.outputEncoding = THREE.LinearEncoding;
    const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 20), pivot = new THREE.Group(), SIZE = 1.45;
    cam.position.z = 5.5; scene.add(pivot);
    const textures = [], mats = FACES.map(([name]) => {
      const c = document.createElement('canvas'); c.width = c.height = 256;
      const x = c.getContext('2d');
      x.fillStyle = name === 'Front' ? front : base; x.fillRect(0, 0, 256, 256);
      x.strokeStyle = T.accent; x.lineWidth = 10; x.strokeRect(8, 8, 240, 240);
      x.fillStyle = T.text; x.font = 'bold 54px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(name.toUpperCase(), 128, 130);
      const t = new THREE.CanvasTexture(c); textures.push(t);
      return new THREE.MeshBasicMaterial({ map: t });
    });
    const cube = new THREE.Mesh(new THREE.BoxGeometry(SIZE, SIZE, SIZE), mats);
    const glow = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: acc, transparent: true, opacity: 0.55, depthWrite: false }));
    glow.visible = false; pivot.add(cube, glow);
    /* ring segments: ring angle t maps to world (cos t, 0, -sin t), so a side facing yaw psi sits at t = psi - 90deg */
    const RY = -0.78, GAP = 0.05, ringG = new THREE.Group(); ringG.rotation.x = -Math.PI / 2; ringG.position.y = RY; pivot.add(ringG);
    const segs = RING.map((name, i) => {
      const m = new THREE.Mesh(new THREE.RingGeometry(1.0, 1.3, 8, 1, i * Math.PI / 4 - Math.PI / 2 - Math.PI / 8 + GAP / 2, Math.PI / 4 - GAP),
        new THREE.MeshBasicMaterial({ color: acc, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false }));
      m.userData = { name, yaw: i * 45 }; m.renderOrder = 1; ringG.add(m); return m;
    });
    [['F', 0], ['L', 90], ['B', 180], ['R', 270]].forEach(([ch, yaw]) => {
      const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
      x.font = 'bold 44px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 6; x.strokeStyle = base; x.strokeText(ch, 32, 34); x.fillStyle = T.text; x.fillText(ch, 32, 34);
      const t = new THREE.CanvasTexture(c); textures.push(t);
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false }));
      const a = yaw * Math.PI / 180; sp.position.set(Math.sin(a) * 1.15, RY, Math.cos(a) * 1.15); sp.scale.set(0.34, 0.34, 1); sp.renderOrder = 2; pivot.add(sp);
    });
    const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), label = document.createElement('div'); label.className = 'sk-cube-label';
    /* what is under the pointer: a cube face, edge or corner ({ z: [-1|0|1 x3] }) or a ring segment ({ seg }) */
    function pick(e) {
      const r = canvas.getBoundingClientRect();
      ndc.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2);
      ray.setFromCamera(ndc, cam);
      const hit = ray.intersectObjects([cube, ...segs])[0];
      if (!hit) return null;
      if (hit.object !== cube) return { seg: hit.object };
      const q = cube.worldToLocal(hit.point.clone());
      return { z: [q.x, q.y, q.z].map(v => Math.abs(v) > SIZE * 0.3 ? Math.sign(v) : 0) };
    }
    const nameOf = z => [['Top', 'Bottom', 1], ['Front', 'Back', 2], ['Left', 'Right', 0]].map(([a, b, i]) => z[i] > 0 ? a : z[i] < 0 ? b : '').filter(Boolean).join(' ');
    function show(p) {
      const z = p && p.z; glow.visible = !!z;
      segs.forEach(m => { const on = !!p && p.seg === m; m.material.opacity = on ? 0.85 : 0.3; m.material.color.copy(on ? hot : acc); });
      label.textContent = z ? nameOf(z) : p && p.seg ? p.seg.userData.name : ''; canvas.style.cursor = p && p.seg ? 'pointer' : '';
      if (!z) return;
      glow.position.set(...z.map(v => v * SIZE * 0.4)); glow.scale.set(...z.map(v => v ? SIZE * 0.22 : SIZE * 0.58));
    }
    let last = null, moved = false, onRing = false;
    canvas.onpointerdown = e => { last = [e.clientX, e.clientY]; moved = false; onRing = !!(pick(e) || {}).seg; canvas.setPointerCapture(e.pointerId); };
    canvas.onpointermove = e => {
      if (!last) return show(pick(e));
      const dx = e.clientX - last[0], dy = e.clientY - last[1];
      if (!moved && Math.hypot(dx, dy) < 4) return;
      moved = true; last = [e.clientX, e.clientY]; show(null); onDrag(dx, onRing ? 0 : dy);   // dragging the ring turns only left and right
    };
    canvas.onpointerup = e => { const p = !moved && pick(e); if (last && p) { if (p.seg) onYaw(p.seg.userData.yaw); else onSnap(p.z); } last = null; };
    canvas.onpointercancel = () => last = null;
    canvas.onpointerleave = () => show(null);
    canvas.onkeydown = e => {
      const k = { ArrowLeft: [-15, 0], ArrowRight: [15, 0], ArrowUp: [0, -15], ArrowDown: [0, 15] }[e.key];
      if (k) { e.preventDefault(); e.stopPropagation(); onDrag(k[0], k[1]); }
    };
    return {
      canvas, label,
      render(camera) { pivot.quaternion.copy(camera.quaternion).invert(); pivot.updateMatrixWorld(true); gl.render(scene, cam); },
      destroy() { textures.forEach(t => t.dispose()); segs.forEach(m => { m.geometry.dispose(); m.material.dispose(); }); gl.dispose(); gl.forceContextLoss(); }
    };
  }

  /* ---------- image packs ---------- */
  async function packModel(renderer, stage, model, prefix, progress) {
    const files = [], W = 640, H = 480, S = makeShooter(renderer, W, H);
    try {
      stage.fit(model); stage.scene.add(model.object);
      const dist = model.radius * 3.6, views = [];
      model.pose(model.clips[0], 0);
      for (const [name, yaw, pitch] of VIEWS) {
        progress(model.item.name + ': ' + name);
        orbit(S.cam, model.center, yaw, pitch, dist); stage.under(pitch);
        const c = S.shot(stage.scene);
        views.push({ canvas: c, label: name }); files.push({ name: prefix + 'views/' + name + '.png', data: bytes(c) });
        await tick();
      }
      files.push({ name: prefix + 'views-sheet.png', data: sheet(model.item.name + ' · views', views, 3, 320, 240) });
      for (const clip of model.clips) {
        const frames = [];
        orbit(S.cam, model.center, 60, 14, dist); stage.under(14);
        for (let i = 0; i < 8; i++) {
          progress(model.item.name + ': ' + clip.name + ' ' + (i + 1) + '/8');
          const t = clip.duration * i / 8; model.pose(clip, t);
          const c = S.shot(stage.scene);
          frames.push({ canvas: c, label: t.toFixed(2) + ' s' });
          files.push({ name: prefix + 'anim/' + slug(clip.id) + '/' + String(i).padStart(2, '0') + '.png', data: bytes(c) });
          await tick();
        }
        files.push({ name: prefix + 'anim/' + slug(clip.id) + '-sheet.png', data: sheet(model.item.name + ' · ' + clip.name, frames, 4, 320, 240) });
      }
      files.push({ name: prefix + 'info.json', data: JSON.stringify(model.info, null, 1) });
    } finally { S.restore(); stage.scene.remove(model.object); }
    return files;
  }
  const readme = what => what + '\n\nStart with the *-sheet.png contact sheets, then open single frames for detail.\nThe front of each model faces +Z. info.json holds sizes, triangle counts, clip timings and any page errors.\nUpload the images to your AI assistant and say what looks wrong.\n';

  /* Main app page: fixed camera views, animation frames, a contact sheet and info.json. */
  async function sceneZip(o) {
    const progress = o.progress || (() => {}), files = [], W = 960, H = 600, S = makeShooter(o.renderer, W, H);
    const animate = o.animate || (() => {}), duration = o.duration || 0, start = o.time || 0;
    try {
      const shots = [];
      const take = (name, cam) => { const c = S.shot(o.scene, cam); shots.push({ canvas: c, label: name }); files.push({ name: 'views/' + name + '.png', data: bytes(c) }); };
      animate(start);
      if (o.camera) { const cur = o.camera.clone(); cur.aspect = W / H; cur.clearViewOffset(); cur.updateProjectionMatrix(); take('current', cur); }
      for (const v of o.views || []) {
        progress('View: ' + v.name);
        S.cam.position.set(...v.pos); S.cam.lookAt(...v.target); take(v.name, S.cam); await tick();
      }
      files.push({ name: 'views-sheet.png', data: sheet((o.name || 'Scene') + ' · views', shots, 3, 320, 200) });
      if (duration && o.views && o.views.length) {
        const v = o.views[0], frames = [];
        S.cam.position.set(...v.pos); S.cam.lookAt(...v.target);
        for (let i = 0; i < 12; i++) {
          progress('Animation ' + (i + 1) + '/12');
          const t = duration * i / 12; animate(t);
          const c = S.shot(o.scene, S.cam);
          frames.push({ canvas: c, label: t.toFixed(2) + ' s' }); files.push({ name: 'anim/' + String(i).padStart(2, '0') + '.png', data: bytes(c) }); await tick();
        }
        files.push({ name: 'anim-sheet.png', data: sheet((o.name || 'Scene') + ' · animation', frames, 4, 320, 200) });
      }
      o.renderer.render(o.scene, S.cam);
      files.push({ name: 'info.json', data: JSON.stringify({ app: o.name, exported: new Date().toISOString(), viewport: [innerWidth, innerHeight], pixelRatio: devicePixelRatio, render: { ...o.renderer.info.render }, errors, userAgent: navigator.userAgent }, null, 1) });
      files.push({ name: 'README.txt', data: readme('Main scene renders of ' + (o.name || 'the app') + '.') });
    } finally { animate(start); S.restore(); }
    await save(slug(o.name || 'scene') + '-scene-' + stamp() + '.zip', zip(files));
    return files.length;
  }

  /* ---------- UI ---------- */
  const CSS = `
.sk{position:absolute;inset:0;pointer-events:none;color:#eef1f7;font:13px/1.35 var(--sk-font,system-ui,sans-serif)}
.sk *{box-sizing:border-box}
.sk-p{position:absolute;pointer-events:auto;background:var(--pn);border:1px solid var(--bd);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px}
.sk-p>*{flex-shrink:0}
.sk-left{left:12px;top:12px;width:232px;max-height:calc(100% - 24px);overflow:auto}
.sk-right{right:12px;top:12px;width:250px;max-height:calc(100% - 24px);overflow:auto}
.sk-bottom{left:50%;transform:translateX(-50%);bottom:12px;width:max-content;max-width:calc(100% - 24px);align-items:center}
.sk-top{left:12px;top:12px;max-width:calc(100% - 24px)}
.sk-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center}
.sk-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.sk-h{font-size:11px;letter-spacing:.1em;text-transform:uppercase;opacity:.65}
.sk button,.sk select{font:inherit;color:inherit;background:var(--bt);border:1px solid var(--bd);border-radius:8px;padding:6px 10px;cursor:pointer;min-height:32px}
.sk select option{color:#111;background:#fff}
.sk button.on{background:var(--ac);border-color:var(--ac);color:var(--on)}
.sk button.go{border-color:var(--ac)}
.sk button:disabled{opacity:.6;cursor:wait}
.sk button:focus-visible,.sk select:focus-visible,.sk input:focus-visible,.sk textarea:focus-visible{outline:2px solid var(--ac);outline-offset:1px}
.sk input[type=range]{width:100%;accent-color:var(--ac)}
.sk textarea{width:100%;min-height:52px;background:var(--bt);color:inherit;border:1px solid var(--bd);border-radius:8px;padding:6px;font:inherit}
.sk label{display:flex;gap:6px;align-items:center;cursor:pointer}
.sk-msg{font-size:12px;opacity:.8;min-height:16px;text-align:center}
.sk-part-inspector{--pn:rgba(14,19,26,.93);--bt:#1b2430;--bd:#324052;--ac:#4cc9f0;--on:#04131a}
.sk-part-inspector .sk-bottom{max-width:calc(100% - 540px);min-width:200px}
.sk-part-inspector.sk-narrow .sk-bottom{max-width:none}
.sk button.sk-part{display:flex;align-items:center;gap:8px;text-align:left;flex:none}
.sk-dot{width:11px;height:11px;border-radius:3px;flex:none}
.sk-flagrow{display:flex;gap:4px}
.sk button.sk-flag{flex:1;min-width:0;text-align:left;font-size:12px;white-space:pre-line}
.sk-part-inspector .sk-right{width:270px;max-height:calc(100% - 100px)}
.sk-part-inspector.sk-narrow .sk-right{width:auto;max-height:none}
.sk-choice{border:1px solid var(--bd);border-radius:8px;margin:0;padding:2px 10px 5px;display:flex;flex-wrap:wrap;gap:4px 14px}
.sk-choice legend{font-size:11px;letter-spacing:.1em;text-transform:uppercase;opacity:.65;padding:0 4px}
.sk-choice label{min-height:26px}
.sk-choice input{accent-color:var(--ac);margin:0}
.sk .sk-pop button:disabled{cursor:default;opacity:.45}
.sk-dock{z-index:6}
.sk-dock.sk-narrow{height:auto}
.sk-corner{position:absolute;right:12px;display:flex;gap:8px;align-items:flex-end;max-width:calc(100% - 24px)}
.sk-up .sk-corner{bottom:12px;flex-direction:column}
.sk-down .sk-corner{top:12px;flex-direction:column-reverse}
.sk-corner>*{pointer-events:auto}
.sk button.sk-fab{background:var(--pn);border-color:var(--ac);border-radius:99px;padding:8px 15px;font-weight:600}
.sk-pop{width:250px;max-width:100%;max-height:var(--room);overflow:auto;background:var(--pn);border:1px solid var(--bd);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px}
.sk [hidden]{display:none!important}
.sk-cubewrap{z-index:4}
.sk-cubebox{position:absolute;top:12px;right:294px;width:132px;pointer-events:none;display:flex;flex-direction:column;align-items:center;gap:2px;user-select:none}
.sk-cubebox>*{pointer-events:auto}
.sk-cubewrap.sk-compact .sk-cubebox{top:8px;left:8px;right:auto}
.sk-cubestage{position:relative;width:132px;height:126px}
.sk canvas.sk-cube{position:static;display:block;flex:none}
.sk-cube{width:132px;height:126px;cursor:grab;touch-action:none;border-radius:10px}
.sk-cube:active{cursor:grabbing}
.sk-cube:focus-visible{outline:2px solid var(--ac)}
.sk .sk-reset{position:absolute;top:0;right:0;z-index:1;width:26px;height:26px;min-height:0;padding:0;border-radius:50%;display:grid;place-items:center;font-size:16px;line-height:1}
.sk-part-inspector .sk-timeline{align-items:stretch;width:420px}
.sk-part-inspector.sk-narrow .sk-timeline{width:auto}
.sk-scrubrow{display:flex;align-items:center;gap:10px}
.sk-scrubrow button{flex:none;width:66px}
.sk-scrubrow input{flex:1;min-width:0}
.sk-timeline .sk-h{text-align:center}
.sk-flagpanel .sk-msg:empty{display:none}
.sk-pophead{display:flex;justify-content:space-between;align-items:center}
.sk .sk-pophead button{min-height:28px;padding:2px 9px}
.sk-corner .sk-msg{background:var(--pn);border-radius:8px;padding:4px 10px}
.sk-corner .sk-msg:empty{display:none}
.sk-note{border:1px solid;border-left-width:5px;border-radius:8px;padding:6px;display:flex;flex-direction:column;gap:5px;flex:none}
.sk-notehead{display:flex;align-items:center;gap:7px}
.sk-notehead b{flex:1;font-weight:600}
.sk-notehead button{min-height:24px;padding:1px 8px}
.sk-tip{position:absolute;z-index:5;pointer-events:none;background:#0b0f15;color:#fff;border:2px solid;border-radius:7px;padding:3px 9px;font:12px system-ui,sans-serif;white-space:nowrap}
.sk-narrow .sk-flagpanel{order:-2!important}
.sk-narrow{top:auto;height:46%;overflow:auto;pointer-events:auto;background:#0b0e14;padding:8px;display:flex;flex-direction:column;gap:8px}
.sk-narrow .sk-p:has(.sk-zips),.sk-narrow .sk-zips{order:-1}
.sk-narrow .sk-p{position:static;transform:none;width:auto;max-width:none;max-height:none;overflow:visible;flex:none}`;
  const el = (tag, props, ...kids) => { const e = Object.assign(document.createElement(tag), props || {}); e.append(...kids.filter(k => k != null)); return e; };
  const TAGS = ['Looks great', 'Shape wrong', 'Stiff or unnatural', 'Parts clip', 'Floating or sinking', 'Too fast', 'Too slow', 'Colour wrong'];

  const injectCss = () => { if (!document.getElementById('sk-css')) document.head.appendChild(el('style', { id: 'sk-css', textContent: CSS })); };
  const skin = (e, T) => { for (const [n, v] of Object.entries({ '--pn': T.panel, '--bt': T.button, '--bd': T.border, '--ac': T.accent, '--on': T.onAccent })) e.style.setProperty(n, v); e.style.color = T.text; };

  /* The same corner button for the host app's own scene page: renders the scene from its named cameras plus animation frames and saves a zip. */
  function sceneButton(o) {
    injectCss();
    const T = themeFor(o.container, o.theme), msg = el('div', { className: 'sk-msg' }), btn = el('button', { type: 'button', className: 'sk-fab', textContent: '⤓ Scene zip', title: 'Download renders of the whole scene' });
    msg.setAttribute('aria-live', 'polite');
    const root = el('div', { className: 'sk sk-part-inspector sk-dock sk-up' }, el('div', { className: 'sk-corner' }, msg, btn)); skin(root, T);
    btn.onclick = async () => {
      btn.disabled = true; btn.textContent = 'Working…';
      try { const cfg = typeof o.scene === 'function' ? o.scene() : o.scene; msg.textContent = 'Saved ' + await sceneZip({ renderer: o.renderer, progress: t => msg.textContent = t, ...cfg }) + ' files'; }
      catch (e) { msg.textContent = e && e.code === 'declined' ? 'Download cancelled' : 'Export failed: ' + (e.message || e.code); }
      btn.disabled = false; btn.textContent = '⤓ Scene zip'; if (o.onDone) o.onDone();
    };
    o.container.append(root);
    return { destroy() { root.remove(); } };
  }

  function mount(o) {
    const meta = STYLES[0], style = meta.id;
    injectCss();
    const NS = o.storageKey || ('studio-kit:' + location.origin + location.pathname);
    const { container, renderer, items } = o;
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputEncoding = THREE.sRGBEncoding;
    const T = themeFor(o.container, o.theme), stage = makeStage(T), camera = new THREE.PerspectiveCamera(35, 1, 0.05, 2000);
    const canvas = renderer.domElement, root = el('div', { className: 'sk sk-' + style });
    const inspect = style === 'part-inspector';
    const S = { wantModels: 'this', wantFlags: 'this', i: 0, clip: null, t: 0, speed: 1, play: true, yaw: 35, pitch: 16, zoom: 1, spin: !inspect && style !== 'review-lab' && style !== 'anim-drawer', skel: false, wire: false, look: null, busy: false, width: 0, height: 0, tint: null };
    const FB = o.feedback || (() => { try { return JSON.parse(localStorage.getItem(NS + ':feedback')) || {}; } catch (e) { return {}; } })();
    const keepFB = () => { try { localStorage.setItem(NS + ':feedback', JSON.stringify(FB)); } catch (e) {} };
    const flags = (() => { try { return JSON.parse(localStorage.getItem(NS + ':flags')) || []; } catch (e) { return []; } })();
    const keepFlags = () => { try { localStorage.setItem(NS + ':flags', JSON.stringify(flags)); } catch (e) {} };
    const picked = new Set();
    let hover = null, mouse = null, draft = '', colourAll = false, focusPart = null;
    const drafts = new Map();   // part name -> text typed for it
    const tip = el('div', { className: 'sk-tip', hidden: true });
    const level = name => picked.has(name) ? 2 : (colourAll || hover === name ? 1 : 0);
    const repaint = () => inspect && model && paint(model, level, S.wire);
    const cache = new Map();
    const get = i => { if (!cache.has(i)) cache.set(i, load(items[i])); return cache.get(i); };
    let model, skel, sync = [], ui = {};
    const msg = el('div', { className: 'sk-msg' }); msg.setAttribute('aria-live', 'polite');
    const flagMsg = el('div', { className: 'sk-msg' }); flagMsg.setAttribute('aria-live', 'polite');
    const fb = () => (FB[model.item.id + '/' + S.clip.id] ||= { rating: 0, tags: [], notes: '', flags: [] });

    function select(i) {
      if (model) stage.scene.remove(model.object);
      S.i = (i + items.length) % items.length; model = get(S.i); S.t = 0; S.zoom = 1;
      stage.scene.add(model.object); stage.fit(model); S.clip = model.clips[0];
      picked.clear(); drafts.clear(); draft = ''; hover = null; tip.hidden = true;
      S.look = null; applyDebug(); buildSkeleton(); render();
    }
    function setClip(c) { S.clip = c; S.t = 0; S.play = true; render(); }
    function applyDebug() {
      if (inspect) return repaint();
      model.object.traverse(n => { if (n.isMesh) { n.material.wireframe = S.wire; if (S.tint && n.material.userData.tint) n.material.color.copy(lin(S.tint)); } });
    }
    function buildSkeleton() {
      if (skel) { stage.scene.remove(skel.line); skel = null; }
      if (!S.skel) return;
      const pairs = [];
      model.object.traverse(n => {
        if (n.userData.joint === undefined) return;
        let p = n.parent; while (p && p !== model.object && p.userData.joint === undefined) p = p.parent;
        if (p && p.userData.joint !== undefined) pairs.push([p, n]);
      });
      const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(pairs.length * 6), 3));
      const line = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x00ff9d, depthTest: false }));
      line.renderOrder = 9; line.frustumCulled = false; stage.scene.add(line); skel = { line, pairs };
    }
    const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
    function pick(x, y) {
      const r = canvas.getBoundingClientRect();
      ndc.set((x - r.left) / r.width * 2 - 1, 1 - (y - r.top) / r.height * 2);
      ray.setFromCamera(ndc, camera);
      const hit = ray.intersectObject(model.object, true).find(h => h.object.userData.partName);
      return hit ? hit.object.userData.partName : null;
    }
    function setHover(name) {
      if (name !== hover) { hover = name; repaint(); }
      canvas.style.cursor = name ? 'pointer' : '';
      tip.hidden = !name || !mouse;
      if (!tip.hidden) {
        const r = container.getBoundingClientRect();
        tip.textContent = name; tip.style.borderColor = partsOf(model).get(name).color;
        tip.style.left = Math.min(mouse[0] - r.left + 14, r.width - tip.offsetWidth - 6) + 'px'; tip.style.top = (mouse[1] - r.top + 14) + 'px';
      }
    }
    function togglePart(name, focus) {
      if (picked.has(name)) picked.delete(name); else { picked.add(name); if (focus) focusPart = name; }
      S.play = false; S.spin = false; repaint(); render();
      const box = focusPart && root.querySelector('textarea[data-part="' + focusPart + '"]'); focusPart = null;
      if (box) box.focus({ preventScroll: false });
    }
    function addFlag() {
      if (!picked.size && !draft.trim()) { flagMsg.textContent = 'Click a part or type a note first'; return; }
      const partNotes = Object.fromEntries([...picked].map(n => [n, (drafts.get(n) || '').trim()]));
      S.play = false;
      flags.push({ item: model.item.id, model: model.item.name, clipId: S.clip.id, clip: S.clip.name, t: +S.t.toFixed(3), parts: [...picked], partNotes, note: draft.trim(), view: { yaw: +S.yaw.toFixed(1), pitch: +S.pitch.toFixed(1), zoom: +S.zoom.toFixed(2) } });
      keepFlags(); draft = ''; drafts.clear(); picked.clear(); repaint(); flagMsg.textContent = 'Flagged'; render();
    }
    function showFlag(f) {
      const i = items.findIndex(m => m.id === f.item); if (i < 0) return;
      if (i !== S.i) select(i);
      S.clip = model.clips.find(c => c.id === f.clipId) || model.clips[0]; S.t = f.t; S.play = false; S.spin = false;
      Object.assign(S, f.view); picked.clear(); f.parts.forEach(n => picked.add(n)); repaint(); render();   // saved notes show in the flag list
    }
    /* each flagged frame rendered from the flagged camera, with its parts coloured */
    async function packFlags(list, flagged, progress) {
      const files = [], mine = flags.filter(f => flagged.has(f.item));
      for (const i of list) {
        const m = get(i), Sh = makeShooter(renderer, 640, 480), parts = partsOf(m), dist = m.radius * 3.6, views = [], prefix = list.length > 1 ? slug(m.item.name) + '/' : '';
        try {
          stage.fit(m); stage.scene.add(m.object); m.pose(m.clips[0], 0); paint(m, () => 1, false);
          for (const [name, yaw, pitch] of VIEWS.filter(v => ['front-3q', 'rear-3q', 'left', 'top'].includes(v[0]))) { orbit(Sh.cam, m.center, yaw, pitch, dist); stage.under(pitch); views.push({ canvas: Sh.shot(stage.scene), label: name }); }
          const map = sheet(m.item.name + ' · parts by colour', views, 2, 480, 360);
          files.push({ name: prefix + 'parts-map.png', data: map });
          files.push({ name: prefix + 'parts.json', data: JSON.stringify([...parts.values()].map(p => ({ part: p.name, colour: p.color, meshes: p.meshes.length })), null, 1) });
          for (const [n, f] of mine.entries()) {
            if (f.item !== m.item.id) continue;
            progress('Flag ' + (n + 1) + '/' + mine.length);
            const clip = m.clips.find(c => c.id === f.clipId) || m.clips[0];
            m.pose(clip, f.t); paint(m, name => f.parts.includes(name) ? 2 : 0, false);
            orbit(Sh.cam, m.center, f.view.yaw, f.view.pitch, m.radius * 3.4 * f.view.zoom); stage.under(f.view.pitch);
            const c = caption(Sh.shot(stage.scene), flagLines(f, n));
            files.push({ name: 'flags/' + String(n + 1).padStart(2, '0') + '-' + slug(f.model + ' ' + f.clip) + '.png', data: bytes(c) });
            await tick();
          }
        } finally { paint(m, () => 0, false); Sh.restore(); stage.scene.remove(m.object); }
      }
      if (mine.length) files.push({ name: 'flags.md', data: '# Flagged frames\n\n' + mine.map(flagText).join('\n\n') + '\n' }, { name: 'flags.json', data: JSON.stringify(mine, null, 1) });
      return files;
    }
    /* items whose flags a choice of 'none' | 'this' | 'all' covers */
    const flaggedIds = scope => new Set(flags.filter(f => scope === 'all' ? items.some(m => m.id === f.item) : scope === 'this' && f.item === model.item.id).map(f => f.item));
    const flagCount = scope => { const ids = flaggedIds(scope); return flags.filter(f => ids.has(f.item)).length; };
    const v = new THREE.Vector3();
    function moveSkeleton() {
      if (!skel) return;
      const a = skel.line.geometry.attributes.position;
      skel.pairs.forEach(([p, n], i) => { p.getWorldPosition(v); a.setXYZ(i * 2, v.x, v.y, v.z); n.getWorldPosition(v); a.setXYZ(i * 2 + 1, v.x, v.y, v.z); });
      a.needsUpdate = true;
    }

    /* widgets */
    const btn = (text, fn, on, cls) => { const b = el('button', { type: 'button', textContent: text, className: cls || '' }); b.onclick = () => { fn(b); refresh(); }; if (on) sync.push(() => b.classList.toggle('on', !!on())); return b; };
    const row = (...k) => el('div', { className: 'sk-row' }, ...k);
    const grid = (...k) => el('div', { className: 'sk-grid' }, ...k);
    const head = t => el('div', { className: 'sk-h', textContent: t });
    const panel = (pos, ...k) => el('div', { className: 'sk-p sk-' + pos }, ...k);
    const itemSelect = () => { const s = el('select', { title: 'Model' }, ...items.map((m, i) => el('option', { value: i, textContent: m.name }))); s.value = S.i; s.onchange = () => select(+s.value); return s; };
    const clipButtons = () => model.clips.map(c => btn(c.name, () => setClip(c), () => S.clip === c));
    const playBtn = () => { const b = btn('', () => S.play = !S.play); sync.push(() => b.textContent = S.play ? 'Pause' : 'Play'); return b; };
    const check = (label, get, set) => { const c = el('input', { type: 'checkbox', checked: get() }); c.onchange = () => set(c.checked); return el('label', null, c, label); };

    async function run(button, job) {
      if (S.busy) return; S.busy = true; const old = button.textContent; button.disabled = true;
      try { msg.textContent = await job(t => msg.textContent = t); }
      catch (e) { msg.textContent = e && e.code === 'declined' ? 'Download cancelled' : 'Export failed: ' + (e.message || e.code); }
      finally { S.busy = false; button.disabled = false; button.textContent = old; if (model) { stage.fit(model); stage.scene.add(model.object); if (skel) skel.line.visible = true; applyDebug(); } resize(); }
    }
    /* indexes of the models that have at least one flagged frame */
    const modelsWithFlags = () => items.map((_, i) => i).filter(i => flags.some(f => f.item === items[i].id));
    /* models is 'none' | 'this' | 'all' | 'flagged' (only the models that have flags, with their flags); flagScope is 'none' | 'this' | 'all' */
    async function exportZip(models, flagScope, progress, send) {
      if (models === 'flagged') flagScope = 'all';
      const renders = models === 'all' ? items.map((_, i) => i) : models === 'flagged' ? modelsWithFlags() : models === 'this' ? [S.i] : [];
      const flagged = flaggedIds(flagScope), count = flagCount(flagScope);
      if (!renders.length && !count) return 'Nothing to export';
      const union = items.map((_, i) => i).filter(i => renders.includes(i) || flagged.has(items[i].id));
      const many = union.length > 1, files = [];
      const wasSkel = skel; if (wasSkel) wasSkel.line.visible = false;
      stage.scene.remove(model.object);
      if (inspect) {
        paint(model, () => 0, false);
        files.push(...await packFlags(union.filter(i => flagScope !== 'none' || renders.includes(i)), flagged, progress));
      }
      for (const i of renders) { const m = get(i); files.push(...await packModel(renderer, stage, m, many ? slug(m.item.name) + '/' : '', progress)); }
      if (wasSkel) wasSkel.line.visible = true;
      const notes = Object.fromEntries(Object.entries(FB).filter(([, f]) => f.rating || f.notes || f.tags.length || f.flags.length));
      if (renders.length && Object.keys(notes).length) files.push({ name: 'feedback.json', data: JSON.stringify(notes, null, 1) });
      files.push({ name: 'studio.json', data: JSON.stringify({ studio: style, models, flags: flagScope, flaggedFrames: count, exported: new Date().toISOString(), errors }, null, 1) });
      const what = [renders.length ? (models === 'all' ? 'all models' : models === 'flagged' ? 'models with flags' : model.item.name) : '', count ? count + ' flagged frame(s), listed in flags.md' : ''].filter(Boolean).join(' and ');
      files.push({ name: 'README.txt', data: (count ? 'Read flags.md first, then flags/*.png (flagged parts are coloured). parts-map.png and parts.json name every component.\n\n' : '') + readme('Studio export: ' + what + '.') });
      if (send) return sendToClaude(files, progress, { studio: style, models, flags: flagScope, what });
      progress('Zipping…');
      const base = !renders.length ? 'flags' : models === 'all' ? 'studio-all-models' : models === 'flagged' ? 'studio-models-with-flags' : slug(model.item.name);
      await save(base + (renders.length && count ? '-with-flags' : '') + '-' + stamp() + '.zip', zip(files));
      const missing = flagScope !== 'none' && !count ? ' (no flags to include)' : '';
      return 'Saved ' + files.length + ' files' + missing;
    }
    const exit = label => o.onExit ? btn(label || 'Exit studio', () => o.onExit()) : null;

    const fab = el('button', { type: 'button', className: 'sk-fab', textContent: '⤓ Export' });
    const pop = el('div', { className: 'sk-pop', hidden: true, id: 'sk-export-menu' }); pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', 'Export');
    const dock = el('div', { className: 'sk sk-part-inspector sk-dock' }, el('div', { className: 'sk-corner' }, pop, msg, fab));
    fab.setAttribute('aria-controls', pop.id); fab.setAttribute('aria-expanded', 'false');
    function openMenu(open) {
      pop.hidden = !open; fab.hidden = open; fab.setAttribute('aria-expanded', String(open));
      if (!open) return;
      msg.textContent = '';
      const go = el('button', { type: 'button', className: 'go', textContent: 'Export zip' }), sendBtn = el('button', { type: 'button', className: 'go', textContent: 'Send to Claude', title: 'Upload the pack straight to Claude, no download needed' });
      const check = () => go.disabled = sendBtn.disabled = S.busy || (S.wantModels === 'none' && !flagCount(S.wantFlags)) || (S.wantModels === 'flagged' && !modelsWithFlags().length);
      const choose = (title, key, options) => el('fieldset', { className: 'sk-choice' }, el('legend', { textContent: title }), ...options.map(([value, text]) => {
        const r = el('input', { type: 'radio', name: 'sk-' + key, value, checked: S[key] === value }); r.onchange = () => { S[key] = value; check(); };
        return el('label', null, r, text);
      }));
      const x = el('button', { type: 'button', className: 'sk-x', textContent: '✕' }); x.setAttribute('aria-label', 'Close export menu'); x.onclick = () => { openMenu(false); fab.focus(); };
      go.onclick = () => { openMenu(false); run(fab, p => exportZip(S.wantModels, S.wantFlags, p)); if (S.busy) fab.textContent = 'Exporting…'; };
      sendBtn.onclick = () => { openMenu(false); run(fab, p => exportZip(S.wantModels, S.wantFlags, p, true)); if (S.busy) fab.textContent = 'Sending…'; };
      pop.replaceChildren(el('div', { className: 'sk-pophead' }, el('b', { textContent: 'Export' }), x),
        choose('Models', 'wantModels', [['none', 'None'], ['this', 'This model'], ['all', 'All'], ['flagged', 'Models with flags (' + modelsWithFlags().length + ')']]),
        choose('Flags', 'wantFlags', [['none', 'None'], ['this', 'This model (' + flagCount('this') + ')'], ['all', 'All (' + flagCount('all') + ')']]),
        el('div', { className: 'sk-row' }, go, sendBtn));
      check();
    }
    fab.onclick = () => { openMenu(true); pop.querySelector('input:checked').focus(); };
    pop.onkeydown = e => { if (e.key === 'Escape') { openMenu(false); fab.focus(); } };

    let vc = null, vcBox = null;
    if (inspect) {
      const look = (yaw, pitch, zoom) => { S.yaw = yaw; S.pitch = pitch; if (zoom) S.zoom = zoom; S.spin = false; };
      vc = viewCube(
        ([x, y, z]) => look(x || z ? Math.atan2(x, z) * 180 / Math.PI : 0, Math.max(-89.9, Math.min(89.9, Math.asin(y / Math.hypot(x, y, z)) * 180 / Math.PI))),
        (dx, dy) => look(S.yaw - dx * 0.8, Math.max(-89.9, Math.min(89.9, S.pitch + dy * 0.8))),
        yaw => look(yaw, S.pitch), T);
      const reset = el('button', { type: 'button', className: 'sk-reset', textContent: '↺', title: 'Reset view and zoom' }); reset.setAttribute('aria-label', 'Reset view and zoom'); reset.onclick = () => look(35, 16, 1);
      vcBox = el('div', { className: 'sk sk-part-inspector sk-cubewrap' }, el('div', { className: 'sk-cubebox' },
        el('div', { className: 'sk-cubestage' }, vc.canvas, reset)));
    }

    const LAYOUT = {
      'part-inspector'() {
        const dot = c => { const d = el('i', { className: 'sk-dot' }); d.style.background = c; return d; };
        const partRow = p => { const b = btn('', () => togglePart(p.name, matchMedia('(pointer: fine)').matches), () => picked.has(p.name), 'sk-part'); b.append(dot(p.color), p.name); b.onpointerenter = () => setHover(p.name); b.onpointerleave = () => setHover(null); return b; };
        const note = el('textarea', { placeholder: 'Anything about the frame as a whole (optional)', value: draft }); note.setAttribute('aria-label', 'Whole frame note'); note.oninput = () => draft = note.value;
        const scrub = el('input', { type: 'range', min: 0, max: 1000 }); scrub.setAttribute('aria-label', 'Scrub'); scrub.oninput = () => { S.play = false; S.t = scrub.value / 1000 * S.clip.duration; refresh(); }; ui.scrub = scrub;
        const time = el('div', { className: 'sk-h' }); ui.time = time;
        const chosen = [...picked].map(n => {
          const colour = partsOf(model).get(n).color, box = el('textarea', { placeholder: 'What is wrong with the ' + n.toLowerCase() + '?', value: drafts.get(n) || '' });
          box.dataset.part = n; box.setAttribute('aria-label', 'Note for ' + n); box.oninput = () => drafts.set(n, box.value);
          box.onfocus = () => setHover(n); box.onblur = () => setHover(null);
          const del = btn('✕', () => togglePart(n)); del.setAttribute('aria-label', 'Remove ' + n);
          const card = el('div', { className: 'sk-note' }, el('div', { className: 'sk-notehead' }, dot(colour), el('b', { textContent: n }), del), box);
          card.style.borderColor = colour; return card;
        });
        const list = flags.map((f, i) => { const go = btn(flagLines(f, i).join('\n'), () => showFlag(f), null, 'sk-flag'), del = btn('✕', () => { flags.splice(i, 1); keepFlags(); render(); }); del.setAttribute('aria-label', 'Delete flag ' + (i + 1)); return el('div', { className: 'sk-flagrow' }, go, del); });
        const copy = btn('Copy as text', async () => { const t = flags.map(flagText).join('\n\n'); try { await navigator.clipboard.writeText(t); flagMsg.textContent = 'Copied'; } catch (e) { note.value = draft = t; note.select(); flagMsg.textContent = 'Select and copy the text in the box'; } });
        return [
          panel('left', itemSelect(), head('Animation'), grid(...clipButtons()), head('Parts'), ...[...partsOf(model).values()].map(partRow)),
          panel('right sk-flagpanel', head(picked.size ? 'Flagging ' + picked.size + ' part' + (picked.size > 1 ? 's' : '') : 'Click a part to select it'),
            ...chosen, note, btn('⚑ Flag this frame', addFlag, null, 'go'), flagMsg,
            check('Show skeleton', () => S.skel, on => { S.skel = on; buildSkeleton(); }),
            check('Wireframe', () => S.wire, on => { S.wire = on; applyDebug(); }),
            check('Colour all parts', () => colourAll, on => { colourAll = on; repaint(); }),
            flags.length ? head('Flagged frames (' + flags.length + ')') : null, ...list, flags.length ? copy : null),
          panel('bottom sk-timeline', time, el('div', { className: 'sk-scrubrow' }, playBtn(), scrub), exit() ? row(exit()) : null)
        ];
      }
    };
    function render() {
      sync = []; ui = {};
      const scroll = [...root.querySelectorAll('.sk-p')].map(p => p.scrollTop), rs = root.scrollTop;
      root.replaceChildren(...LAYOUT[style]());
      if (inspect && !pop.hidden) openMenu(true);   // counts follow new or deleted flags
      root.querySelectorAll('.sk-p').forEach((p, i) => p.scrollTop = scroll[i] || 0); root.scrollTop = rs;
      refresh(); resize();
    }
    function refresh() { sync.forEach(f => f()); }

    /* Wide: canvas fills the box and the model is centred in the space the panels leave.
       Narrow: canvas takes the top, controls scroll underneath. */
    function resize() {
      const w = container.clientWidth, h = container.clientHeight, narrow = w < 720;
      if (!w || !h) return;
      root.classList.toggle('sk-narrow', narrow); dock.classList.toggle('sk-up', !narrow); dock.classList.toggle('sk-down', narrow);
      const ch = narrow ? Math.round(h * 0.54) : h;
      dock.style.setProperty('--room', h - 24 + 'px');
      if (vcBox) vcBox.classList.toggle('sk-compact', narrow);
      renderer.setSize(w, ch, false); canvas.style.width = w + 'px'; canvas.style.height = ch + 'px';
      let l = 0, r = 0, b = 0, t = 0;
      if (!narrow) for (const p of root.children) {
        const c = p.classList;
        if (c.contains('sk-left')) l = p.offsetWidth + 12; else if (c.contains('sk-right')) r = p.offsetWidth + 12;
        else if (c.contains('sk-bottom')) b = p.offsetHeight + 12; else if (c.contains('sk-top')) t = p.offsetHeight;
      }
      camera.aspect = w / ch;
      const fw = Math.max(w - l - r, w * 0.3), fh = Math.max(ch - b - t * 0.5, ch * 0.4);
      S.fitScale = Math.max(1, ch / fh, (ch / fw) * 1.05);
      camera.setViewOffset(w, ch, (r - l) / 2, (b - t * 0.5) / 2, w, ch);
    }

    /* drag to orbit, wheel or pinch to zoom */
    const ptr = new Map(); let pinch = 0;
    let start = null;
    const down = e => { start = ptr.size ? null : [e.clientX, e.clientY]; ptr.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture(e.pointerId); };
    const move = e => {
      if (e.pointerType === 'mouse') mouse = [e.clientX, e.clientY];
      const p = ptr.get(e.pointerId); if (!p) return;
      if (start && Math.hypot(e.clientX - start[0], e.clientY - start[1]) < 6) return;   // still a click
      start = null;
      if (ptr.size === 2) {
        ptr.set(e.pointerId, [e.clientX, e.clientY]); const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch) S.zoom = Math.min(3, Math.max(0.3, S.zoom * pinch / d)); pinch = d;
      } else {
        S.yaw -= (e.clientX - p[0]) * 0.4; S.pitch = Math.min(inspect ? 89.9 : 88, Math.max(inspect ? -89.9 : -5, S.pitch + (e.clientY - p[1]) * 0.3)); S.spin = false;
        ptr.set(e.pointerId, [e.clientX, e.clientY]); refresh();
      }
    };
    const up = e => {
      ptr.delete(e.pointerId); pinch = 0;
      if (inspect && start && e.type === 'pointerup' && e.button === 0) { const name = pick(e.clientX, e.clientY); if (name) togglePart(name, e.pointerType === 'mouse'); }
      start = null;
    };
    const leave = () => { mouse = null; if (inspect) setHover(null); };
    const wheel = e => { e.preventDefault(); S.zoom = Math.min(3, Math.max(0.3, S.zoom * (1 + Math.sign(e.deltaY) * 0.1))); };
    const events = [['pointerdown', down], ['pointermove', move], ['pointerup', up], ['pointercancel', up], ['pointerleave', leave], ['wheel', wheel]];
    events.forEach(([n, f]) => canvas.addEventListener(n, f, { passive: false }));
    canvas.style.touchAction = 'none';

    [root, dock, vcBox].forEach(e => e && skin(e, T)); tip.style.background = T.button; tip.style.color = T.text;
    container.append(root, tip);
    if (inspect) container.append(dock, vcBox);
    select(0);

    const target = new THREE.Vector3();
    return {
      meta,
      select: i => select(i),
      zip: (all, progress) => { const scope = all ? 'all' : 'this'; return exportZip(scope, inspect ? scope : 'none', progress || (() => {})); },
      resize,
      frame(dt) {
        if (S.busy) return;
        if (S.play) S.t = (S.t + dt * S.speed) % S.clip.duration;
        if (S.spin) S.yaw = (S.yaw + dt * 18) % 360;
        model.pose(S.clip, S.t); moveSkeleton();
        if (ui.time) ui.time.textContent = S.clip.name + ' · ' + S.t.toFixed(2) + ' s';
        if (ui.scrub) ui.scrub.value = S.t / S.clip.duration * 1000;
        target.copy(model.center);
        if (S.look === 'Face') target.y += model.dim.y * 0.22, target.z += model.dim.z * 0.25;
        if (S.look === 'Feet') target.y -= model.dim.y * 0.28;
        orbit(camera, target, S.yaw, S.pitch, model.radius * 3.4 * S.zoom * (S.fitScale || 1));
        stage.under(S.pitch);
        if (vc) vc.render(camera);
        if (inspect && mouse && !ptr.size) setHover(pick(mouse[0], mouse[1]));
        renderer.render(stage.scene, camera);
      },
      destroy() {
        events.forEach(([n, f]) => canvas.removeEventListener(n, f));
        root.remove(); tip.remove(); dock.remove(); if (vc) { vc.destroy(); vcBox.remove(); } canvas.style.cursor = ''; if (model) stage.scene.remove(model.object);
      }
    };
  }
  window.StudioKit = { styles: STYLES, mount, sceneButton, sceneZip, zip, save, errors };
})();
````