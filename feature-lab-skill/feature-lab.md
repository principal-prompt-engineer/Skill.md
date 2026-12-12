---
name: feature-lab
description: Embed an interactive, hotkey-toggled Feature Lab side panel into web apps, games, prototypes, and iterative UI builds. Use when building a new version of an app or prototype and the user wants to toggle individual new features on or off, mark features as accepted or rejected, add per-feature review notes, and copy structured feedback back to an AI assistant (like Claude) for iteration or fixes.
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
   - Include a subtle floating pill button in a corner (e.g., bottom-right) showing the hotkey hint (`[Shift+L] Feature Lab`) so the user can also open it with a click.
   - Start with the panel **collapsed/hidden** by default so it does not clutter the initial viewport, while **all newly added features start enabled (`true`)**.

2. **Version Delta Registry**:
   - Define a `FEATURE_LAB_MANIFEST` array listing every feature added since the previous version.
   - Each entry in the manifest includes:
     - `id`: unique kebab-case identifier (e.g., `volumetric-clouds`, `rescued-helicopter-model`)
     - `title`: short human-readable feature name
     - `version`: version tag where it was introduced (e.g., `v9`)
     - `description`: one-line summary of what changed or what to look for
     - `enabled`: `true` initially
     - `status`: `'pending'` initially (can be toggled to `'accepted'` or `'needs-fix'`)
     - `note`: `''` initially
     - `onToggle(enabled)`: callback that cleanly enables or disables the feature at runtime (e.g., toggling Three.js group/mesh `.visible`, shader uniforms, animation loop flags, or DOM classes) without requiring a reload.

3. **Per-Feature Review Controls**:
   - **Enable/Disable Switch**: Turns the feature on or off immediately in the live scene/app so the user can isolate visual regressions or performance impacts one feature at a time.
   - **Accept / Flag Buttons**: Quick review buttons (`Accept` vs `Flag / Fix`) on each feature card.
   - **Notes Field**: Compact text input or auto-expanding textarea on each feature card for specific observations, bugs, or tweak requests.
   - **Persistence**: Save toggle states, review statuses, and notes in `localStorage` keyed by app/version name, plus provide a **Reset All** button to restore all features to enabled and clear notes.

4. **One-Click Copy Report for Claude**:
   - Provide a prominent **Copy Feedback for Claude** button at the bottom of the side panel.
   - Format the copied clipboard text as clean, structured Markdown grouped by status (`Needs Fix / Notes`, `Disabled Features`, and `Accepted Features`) so the user can paste it directly into their next message to Claude without reformatting.
   - Show brief visual confirmation (`Copied to clipboard!`) on click.

5. **Bulk Controls**:
   - Include two prominent quick-action buttons at the top of the panel, directly under the header: **All OFF** (disables every feature, reverting the app to its baseline) and **All ON** (enables every feature).
   - Each bulk action must call every affected feature's `onToggle(enabled)` (skipping features already in the target state), update `enabled`, refresh all switches in the panel, and persist to `localStorage`.
   - Bulk controls change only the `enabled` flag. They never touch `status` or `note`, which keeps them distinct from **Reset All** (which also clears notes and review statuses).
   - Disable the button that matches the current state (e.g., **All ON** is disabled when every feature is already on) so the user can see where they stand.

6. **Live Status Badge**:
   - Show a badge in the panel header in the form `N / M ON` (e.g., `7 / 9 ON`), where `N` is the number of enabled features and `M` is the total in the manifest.
   - Mirror the badge on the floating pill (e.g., `[Shift+L] Feature Lab · 7 / 9 ON`) so the state is visible while the panel is collapsed.
   - Update the badge immediately on every individual toggle, bulk action, Reset All, and state restore from `localStorage`.
   - Visually distinguish states: a neutral/accent style when all are ON, and a warning style when any feature is OFF, so the user notices they are not viewing the full build.

7. **Graduation Lifecycle**:
   - The Feature Lab is a temporary staging area, not a permanent registry. Once the user approves a feature (typically marked `Accept`, and listed under `Accepted Features` in the copied report), it **graduates**: remove its entry from `FEATURE_LAB_MANIFEST`, delete its `onToggle` wiring, and make its behavior permanent and unconditional in the core build.
   - Only graduate features the user has explicitly approved. Features that are `pending` or flagged `Flag / Fix` stay in the manifest and remain toggleable.
   - Graduating a feature must not change how the app looks or behaves when the feature was ON. Never graduate a feature that is currently toggled OFF without confirming with the user, since that would silently change the baseline.
   - Clean up after graduation: drop the feature's stale entry from `localStorage` (and ignore or prune unknown ids when restoring saved state), so removed ids never resurface or break the badge count. The `N / M ON` badge and bulk buttons update automatically because `M` is derived from the manifest.
   - When the next version ships, its manifest contains only the features added since the previous version plus any still-unverified ones carried over. Bump `FEATURE_LAB_VERSION` so the new version starts with a fresh storage key.
   - If the manifest becomes empty, remove the floating pill and panel entirely rather than showing an empty lab.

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

### 3. Graduation Lifecycle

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