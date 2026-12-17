---
name: feature-lab
description: Embed an interactive, hotkey-toggled Feature Lab side panel into web apps, games, prototypes, and iterative UI builds. Use when building a new version of an app or prototype and the user wants to toggle individual new features on or off, mark features as accepted or rejected, add per-feature review notes, copy structured feedback back to an AI assistant (like Claude) for iteration or fixes, and see which features have been sent back.
---

# Feature Lab

Embed a self-contained, zero-dependency interactive **Feature Lab** side panel into iterative web builds (HTML/JS/CSS, React, Three.js, Canvas apps) so the user can test every newly added feature in isolation, accept or reject changes, record notes, and copy a clean prompt-ready review report back to Claude or another coding assistant.

## When to Use

- The user asks to include a Feature Lab, feature flag panel, or version review overlay in an app or prototype.
- You are delivering an updated version (e.g., v2, v6, v8) of an interactive web app, game, or 3D scene and want to give the user fine-grained control over everything added since the previous version.
- The user wants to toggle individual features off one at a time, accept/reject features, write per-feature feedback notes, and copy those notes for follow-up fixes.

## Core Requirements

Every Feature Lab implementation must provide these capabilities out of the box:

1. **Hotkey Toggle & Discrete Trigger**:
   - Bind a keyboard hotkey (default: `Shift+L`, or `F` when it does not conflict with camera focus; ignore keypresses when focus is inside an `<input>` or `<textarea>`).
   - Include a subtle floating pill button in a corner (e.g., bottom-right) showing the hotkey hint (a `Shift+L` key chip, `Feature Lab`, then the status badge) so the user can also open it with a click. Give the panel a **Close** button, and hide the pill while the panel is open.
   - **Dock the panel, never overlay it.** It is a sibling of the app in a flex layout, so opening it shrinks the app's view and closing it gives the space back. On screens 700px wide or less, dock it below the app (55% of the height). Canvas and WebGL apps must resize their renderer and camera from the container's size when the panel opens or closes (e.g. with a `ResizeObserver`), not from `window.innerWidth`.
   - **The panel has its own vertical scroll bar.** Give it a fixed full height, `min-height: 0` and `overflow-y: auto`, keep its children from shrinking (`flex-shrink: 0`), and leave the scroll bar visible (never `scrollbar-width: none`). Set `color-scheme: dark` on dark themes so the bar matches. The app itself must not scroll when the panel does.
   - Start with the panel **collapsed/hidden** by default so it does not clutter the initial viewport, while **all newly added features start enabled (`true`)**.

2. **Version Delta Registry**:
   - Define a `FEATURE_LAB_MANIFEST` array listing every feature added since the previous version.
   - Use one entry per feature. Do not bundle several independent additions (e.g., five new models) under one toggle.
   - Each entry in the manifest includes:
     - `id`: unique kebab-case identifier (e.g., `volumetric-clouds`, `rescued-helicopter-model`). Keep it the same across versions while the feature stays in the lab.
     - `title`: short human-readable feature name
     - `version`: version tag where it was introduced (e.g., `v9`)
     - `description`: one-line summary of what changed or what to look for
     - `enabled`: `true` initially
     - `status`: `'pending'` initially (can be toggled to `'accepted'` or `'fix'`)
     - `note`: `''` initially
     - `sent`: `null` initially (see **Sent-Back Highlighting**)
     - `onToggle(enabled)`: callback that cleanly enables or disables the feature at runtime (e.g., toggling Three.js group/mesh `.visible`, shader uniforms, animation loop flags, or DOM classes) without requiring a reload.

3. **Per-Feature Review Controls**:
   - **Enable/Disable Switch**: Turns the feature on or off immediately in the live scene/app so the user can isolate visual regressions or performance impacts one feature at a time.
   - **Accept / Flag Buttons**: Quick review buttons (`Accept` vs `Flag / Fix`) on each feature card.
   - **Notes Field**: Compact text input or auto-expanding textarea on each feature card for specific observations, bugs, or tweak requests.
   - **Persistence**: Save toggle states, review statuses, notes, and sent markers in `localStorage` keyed by app/version name, plus provide a **Reset All** button to restore all features to enabled and clear notes and sent markers.

4. **One-Click Copy Report for Claude**:
   - Provide a prominent **Copy Feedback for Claude** button at the bottom of the side panel.
   - Format the copied clipboard text as clean, structured Markdown grouped by status (`Needs Fix / Notes`, `Disabled Features`, and `Accepted Features`) so the user can paste it directly into their next message to Claude without reformatting. Include each feature's `id`.
   - Show brief visual confirmation (`Copied to clipboard!`) on click, and clear it after a few seconds.

5. **Sent-Back Highlighting**:
   - A feature counts as sent back when it goes into a copied report as flagged, with a note, or disabled. Accepted features with none of these are not marked.
   - Mark only after the clipboard write succeeds. Store `sent: { version, at, status, note, enabled }`, a snapshot of what was copied.
   - Highlight the card with a color used by no other state (e.g., violet border and tint) and a badge reading `Sent to Claude · v9`. Accept/Flag styling must remain visible.
   - If the status, note, or toggle later differs from the snapshot, change the badge to `Changed since sent`, so the user knows to copy again.
   - Add a `Sent` filter if the panel has filters.
   - **In the next version**, a new storage key would lose the marker, so write it into the build: for every entry you received feedback on, set `returned: { version: 'v9', note: '<what the user sent>' }` in the manifest. Show the same highlight with the badge `Sent back in v9 · recheck` and the note underneath. Reset the entry's `status` to `'pending'` so the user reviews it again. Reset All does not remove `returned`.
   - If you could not address a returned item, say so in its `description`.

6. **Bulk Controls**:
   - Include two prominent quick-action buttons at the top of the panel, directly under the header: **All OFF** (disables every feature, reverting the app to its baseline) and **All ON** (enables every feature).
   - Each bulk action must call every affected feature's `onToggle(enabled)` (skipping features already in the target state), update `enabled`, refresh all switches in the panel, and persist to `localStorage`.
   - Bulk controls change only the `enabled` flag. They never touch `status`, `note`, or `sent`, which keeps them distinct from **Reset All**.
   - Disable the button that matches the current state (e.g., **All ON** is disabled when every feature is already on) so the user can see where they stand.

7. **Live Status Badge**:
   - Show a badge in the panel header in the form `N / M ON` (e.g., `7 / 9 ON`), where `N` is the number of enabled features and `M` is the total in the manifest.
   - Mirror the badge on the floating pill (e.g., `[Shift+L] Feature Lab (7 / 9 ON)`, with the count in its own badge) so the state is visible while the panel is collapsed.
   - Update the badge immediately on every individual toggle, bulk action, Reset All, and state restore from `localStorage`.
   - Visually distinguish states: a neutral/accent style when all are ON, and a warning style when any feature is OFF, so the user notices they are not viewing the full build.

8. **Graduation Lifecycle**:
   - The Feature Lab is a temporary staging area, not a permanent registry. Once the user approves a feature (typically marked `Accept`, and listed under `Accepted Features` in the copied report), it **graduates**: remove its entry from `FEATURE_LAB_MANIFEST`, delete its `onToggle` wiring, and make its behavior permanent and unconditional in the core build.
   - Only graduate features the user has explicitly approved. Features that are `pending` or flagged `Flag / Fix` stay in the manifest and remain toggleable.
   - Graduating a feature must not change how the app looks or behaves when the feature was ON. Never graduate a feature that is currently toggled OFF without confirming with the user, since that would silently change the baseline.
   - Clean up after graduation: drop the feature's stale entry from `localStorage` (and ignore or prune unknown ids when restoring saved state), so removed ids never resurface or break the badge count. The `N / M ON` badge and bulk buttons update automatically because `M` is derived from the manifest.
   - When the next version ships, its manifest contains only the features added since the previous version plus any still-unverified ones carried over. Bump `FEATURE_LAB_VERSION` so the new version starts with a fresh storage key.
   - If the manifest becomes empty, remove the floating pill and panel entirely rather than showing an empty lab. Keep this runtime check in every build.

## Visual Style

The layout and sizes are the same in every app. Only the theme colors change.

### Sizes

| Element | Text | Padding / size | Radius |
|---|---|---|---|
| Floating pill (16px from corner) | 11.5px / 600 | `8px 13px`, gap 7px | 999px |
| Key chip in pill | 10px monospace | `2px 6px` | 5px |
| Panel (docked right, full height, scrolls) | | width 372px, `14px 15px`, gap 9px | 0, 1px line on the inner edge |
| Title | 13px / 800, uppercase, `.05em`, accent | | |
| Subtitle | 10.5px, muted | 2px top margin | |
| Close | 11px | `4px 8px` | 6px |
| Status badge | 10px / 800 | `2px 7px` | 99px |
| All OFF / All ON | 11px / 700 | `7px`, two equal columns, gap 6px | 7px |
| Search (if present) | 11px | `6px 9px` | 7px |
| Filter buttons (if present) | 10px / 600 | `4px 5px`, gap 4px | 6px |
| Card (8px apart) | | `10px 11px` | 9px |
| Card name | 12px / 700 | | |
| Version badge | 9.5px / 700 | `1px 6px` | 99px |
| Description | 10.5px, line-height 1.35, muted | 8px bottom margin | |
| ON / Accept / Flag / Fix | 10.5px / 600 | `5px 6px`, columns `1.05fr 1fr 1.15fr`, gap 5px | 6px |
| Note textarea | 11px | `6px 8px`, min-height 42px | 6px |
| Reset All / Copy | 11px / 700 (Reset 600) | columns `1fr 1.65fr`, Copy `8px` | 7px |
| Copy confirmation | 10.5px | min-height 15px | |

Font: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif`. Prefix classes and ids with `flab-` and reset margin, padding and line-height inside the lab, so host styles cannot change these sizes. A disabled feature's card has opacity 0.52.

### State colors (fixed in every app)

| State | Fill | Border |
|---|---|---|
| ON button active (blue) | `#0ea5e9` | `#38bdf8` |
| Accept active (green) | `#14532d` | `#2dd4bf` |
| Flag / Fix active (red) | `#7f1d1d` | `#f87171` |
| Sent marker (violet) | `#2a1f52` card | `#a78bfa` |
| Badge warning (amber) | `#713f12`, text `#fde68a` | `#f59e0b` |

Active buttons use white text. Inactive buttons use the theme's control color. Accepted and flagged cards take the green or red border.

### Theme colors (match the host app)

Panel, card, control and field surfaces, lines, text, title, pill border, neutral badge, focus ring and the Copy button come from the app the lab is embedded in. Define them as variables (`--accent`, `--accent-strong`, `--panel`, `--surface`, `--control`, `--field`, `--line`, `--text`, `--muted`) and fill them from the app's own palette. If the app has no clear palette, use dark slate with a sky accent: panel `rgba(15,21,31,.96)`, card `rgba(30,39,54,.65)`, line `rgba(148,163,184,.18)`, text `#f1f5f9`, muted `#94a3b8`, accent `#38bdf8`.

## Implementation Blueprint

### 1. Feature Registry Pattern

```javascript
const FEATURE_LAB_VERSION = 'v9';
const STORAGE_KEY = `feature_lab_${FEATURE_LAB_VERSION}`;

const featureManifest = [
  {
    id: 'feature-slug',
    title: 'Feature Name',
    version: FEATURE_LAB_VERSION,
    description: 'Concise description of what was added since the prior version.',
    enabled: true,
    status: 'pending', // 'pending' | 'accepted' | 'fix'
    note: '',
    sent: null,        // set when copied back to Claude
    // returned: { version: 'v8', note: '...' },  // carried-over feedback
    onToggle: (enabled) => {
      // Toggle mesh visibility, shader uniform, event listener, or UI element
    }
  }
];
```

### 2. Bulk Controls & Status Badge

```javascript
function setFeatureEnabled(feature, enabled) {
  if (feature.enabled === enabled) return;
  feature.enabled = enabled;
  feature.onToggle(enabled);
}

function setAllFeatures(enabled) {
  featureManifest.forEach(f => setFeatureEnabled(f, enabled));
  saveFeatureLabState();   // persist to localStorage
  renderFeatureLab();      // refresh switches, badge, and bulk buttons
}

function updateStatusBadge() {
  const on = featureManifest.filter(f => f.enabled).length;
  const total = featureManifest.length;
  const label = `${on} / ${total} ON`;

  // Panel header badge + floating pill badge
  document.querySelectorAll('[data-lab-badge]').forEach(el => {
    el.textContent = label;
    el.classList.toggle('lab-badge--warn', on < total);
  });

  // Disable the bulk button that would be a no-op
  document.querySelector('[data-lab-all-on]').disabled = on === total;
  document.querySelector('[data-lab-all-off]').disabled = on === 0;
}

// Wire up
document.querySelector('[data-lab-all-on]').addEventListener('click', () => setAllFeatures(true));
document.querySelector('[data-lab-all-off]').addEventListener('click', () => setAllFeatures(false));
```

Call `updateStatusBadge()` from the render function so every toggle, bulk action, Reset All, and `localStorage` restore keeps it in sync.

### 3. Sent-Back Marker

```javascript
function markSent(features) {      // call after clipboard write succeeds
  const at = new Date().toISOString();
  features.forEach(f => {
    f.sent = { version: FEATURE_LAB_VERSION, at,
               status: f.status, note: f.note, enabled: f.enabled };
  });
  saveFeatureLabState();           // must include f.sent
  renderFeatureLab();
}

const needsSending = f => f.status === 'fix' || f.note.trim() !== '' || !f.enabled;

function sentLabel(f) {
  if (f.sent) {
    const changed = ['status', 'note', 'enabled'].some(k => f[k] !== f.sent[k]);
    return changed ? 'Changed since sent' : `Sent to Claude · ${f.sent.version}`;
  }
  return f.returned ? `Sent back in ${f.returned.version} · recheck` : '';
}

// In the copy handler, after writeText resolves:
markSent(featureManifest.filter(needsSending));
```

In the card renderer, add a `is-sent` class and the badge when `sentLabel(f)` is not empty. Re-render the badge when a note changes, without losing textarea focus.

### 4. Graduation Lifecycle

Graduation is a code edit, not a runtime action. Before and after:

```javascript
// BEFORE (v9): feature lives in the lab, gated by its toggle
const featureManifest = [
  {
    id: 'volumetric-clouds',
    title: 'Volumetric Clouds',
    version: 'v9',
    description: 'Raymarched cloud layer above the terrain.',
    enabled: true,
    status: 'accepted',   // approved by the user
    note: '',
    onToggle: (on) => { cloudGroup.visible = on; }
  },
  { id: 'rescued-helicopter-model', /* ... still 'pending' ... */ }
];

// AFTER (v10): clouds are permanent core behavior; the lab keeps only unverified features
scene.add(cloudGroup);   // unconditional, no toggle, no manifest entry
const featureManifest = [
  { id: 'rescued-helicopter-model', /* ... */ }
];
```

On restore, ignore saved state for ids that no longer exist so graduated features cannot reappear or skew the badge:

```javascript
function restoreFeatureLabState() {
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(STORAGE_KEY)) || {}; } catch {}

  const knownIds = new Set(featureManifest.map(f => f.id));
  Object.keys(saved).forEach(id => { if (!knownIds.has(id)) delete saved[id]; }); // prune graduated ids

  featureManifest.forEach(f => {
    const s = saved[f.id];
    if (!s) return;
    f.status = s.status ?? f.status;
    f.note = s.note ?? f.note;
    f.sent = s.sent ?? null;
    setFeatureEnabled(f, s.enabled ?? true);
  });

  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(saved)); } catch {}
  renderFeatureLab();   // also refreshes the badge
}

// Hide the lab entirely once everything has graduated
if (featureManifest.length === 0) {
  document.querySelector('[data-lab-pill]')?.remove();
  document.querySelector('[data-lab-panel]')?.remove();
}
```
