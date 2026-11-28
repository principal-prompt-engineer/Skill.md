---
name: multiplayer-lobby
description: Use when building a local (same-screen) game or app for 4 or more players using gamepads and/or keyboard. Covers detecting and listing controllers, joining, name entry, saved players and profiles, per-player difficulty, the shared round-options block (grouped list with a live preview card, with optional picture pickers), auto-start, pause and settings ownership, disconnects, split-screen fairness and leaderboards. Also use for any "press any button to join" lobby, or for a lobby screen where players choose the game mode, course, length, rounds, screen layout or CPU players.
---

# Local 4+ player lobby

Use this whenever more than 3 people share one computer. Reference implementation: the "Ski Run" lobby (up to 5 players, one controller each, plus one keyboard player).

## 1. Detect and list controllers honestly
- Only list controllers that have actually been detected. Never show placeholder rows for pads that do not exist. A single "Press a button on each controller to join" card is shown while nobody has joined.
- Browsers expose a gamepad only after its first button press, so call the header count "N controllers active", not "connected".
- Persistent header: controller count, players joined. Tooltip: the `id` of each pad.
- Settings > Controllers: for each detected pad show index, `id`, `mapping`, button and axis counts, rumble support, the player it belongs to (or "not joined"), live pressed buttons, and a Buzz button (`vibrationActuator.playEffect('dual-rumble', ...)`) so people can tell which physical controller is which.
- Explain the limits: no serial number exists. Identical models share one `id`, and the index follows connection order and can change after a reconnect. Players should put a coloured sticker matching their player colour on each controller. Chrome and XInput commonly cap at 4 pads, so 5+ may need Firefox, DirectInput pads, or a keyboard player.

## 2. Joining
- No player-count picker. A device joins by pressing any button (Enter or Space on the keyboard; only one keyboard player). Identify players by device id (`gamepad.index` or `'kb'`), never by list position.
- Use a fixed array of 5 slots. The slot index sets colour and screen order for the whole session. When someone leaves, leave a gap; do not shift other players. Hide empty slots, and a new joiner takes the first gap.
- Ignore `event.repeat` for keys, and use edge detection for pad buttons so a held button does not skip steps.

## 3. Per-player setup: name, level, ready
Each player card shows three progress dots (name, level, ready), the current step, and a one-line hint for that step. Steps never need the mouse.
1. **Name.** A scrolling list of saved names (about 5 visible, selection highlighted) plus "+ New name" and "Skip". Typing on a gamepad uses a horizontal letter wheel: left/right changes the letter, with many letters shown either side (about 9 each way, fading), held direction auto-repeats (about 380 ms delay then 90 ms), up/down jumps several letters, A adds the letter, B deletes the last letter (cancels if empty), Start finishes. Use the full width of the screen for the typing card. Keyboard users just type, Enter finishes, Esc cancels.
2. **Level.** Chips, with the selected one checked and a short description under it. Left/right changes it, A confirms.
3. **Ready.** A large READY badge; B steps back.
- Button roles: A selects, B goes back, Start opens Settings in the lobby (and pauses in a race). Decide the physical button mapping once (the ski game maps A to gamepad button 1 and B to button 0), and show it in the Controls help.

## 4. Shared round options
Show the round settings (game mode, length, rounds, screen layout, map, CPU players, course and any mode-specific extras) in the lobby as one block above the player cards. Any joined player can change them, and every change clears all Ready flags so nobody is rushed into a round they did not agree to. A flat list of nine same-weight rows is hard to scan and does not show what the choices mean, which is why the default below groups the rows and adds a live preview.

There are two designs. **A is the default.** **A+ is an option that needs the user's agreement** (see "Choosing between A and A+").

```
A                                             A+
 title                                         title
 [preview card] RACE     Game   ◀ Car race ▶  GAME  [tile][tile][tile][tile][tile]  [summary
                         Length 3 laps •       TRACK [thumb][thumb][thumb][thumb]    card]
                TRACK    Course Kitchen        RACE ...       TRACK ...    DISPLAY ...
                DISPLAY  Screen Grid split     [player cards ........ ][press any button]
 [player cards ........ ][press any button]    description of the selected row
 description of the selected row
```

### Option A: grouped list with a live preview card (default)
- **Grouped list.** Put the rows under small-caps headings with a thin divider, for example RACE (game, length, rounds, CPU players), TRACK (course, width, toggles) and DISPLAY (screen, map). Use 2 to 4 groups. Rows that only exist for one mode appear only in that mode and join the nearest group. Each row is a grey right-aligned label and a white value; the selected row shows `▶` before the label and `◀ ▶` around the value, and the value turns the accent colour. Put a `•` after any value that differs from its default, so people can see what has been changed.
- **Live preview card.** Put a card beside the list (about 330 px wide, as tall as the list). It shows the game icon and world, an outline thumbnail of the chosen course, summary chips (length, rounds, width, active toggles), the starting grid as dots (one filled dot per joined player in that player's slot colour, hollow dots for CPU players, and "N cars"), and, on a row of its own at the bottom, a small diagram of the screen split (1 pane, 2 vertical, 2 horizontal, 2 by 2) with a two-line caption beside it: the screen layout name, then the map choice. It updates on every change and is never interactive. It lets players confirm the setup at a glance without reading every row.
- **Card layout.** Lay the card out top to bottom from measured heights: header, course outline, chips, grid dots, then the split row. Do not pin the bottom items at fixed offsets from the card's bottom edge. Chips wrap to a variable number of rows and the course outline is flexible, so fixed offsets make the dots, the diagram and its text collide. Measure the chip rows once and use that for both the card height and the drawing, give the card a minimum height that fits all parts, and let the course outline take whatever height is left. Draw the split diagram as separate filled panes with a small gap (not a box with lines through it), and put its caption beside it, never on or under its bottom edge. Check the card in every screen mode, with the most chips switched on, and at both the normal and the compact (short window) layout.
- **Description line.** While a round option is selected, replace the generic hint line under the cards with one sentence about that row ("Track width: wider roads are more forgiving"). While a player card is selected, show the normal step hint.
- **Cursor.** One linear list, top to bottom through the groups. Up/Down moves between rows, Left/Right changes the value, A (or a click on the row) steps the value forward and wraps. Pressing Up on a player's first row enters the list at its last row, and pressing Down on the last row returns to that player's card. Show each player's badge beside the row they are on so everyone can see who is editing what. Make the whole row a hit target for mouse and touch.
- **Sizing.** Rows about 24 px high at about 19 px text. Keep the player cards at full size: the options must end above them. If the rows plus card do not fit, drop a group into a second column before shrinking the player cards, and as a last resort consider A+.

### Option A+: picture pickers for game and course (ask first)
- **Pickers.** Replace the Game and Course rows with two picture rows, each with a small-caps caption on the left (the selected one gets `▶` and the player badge). Game tiles are about 100 x 80 px (icon and short name); course tiles are about 128 x 80 px (an outline of the course, drawn from the course data, and its name). The chosen tile has an accent border, and a glow while the cursor is on that row. Left/Right moves the selection and a click picks a tile.
- **Slimmer summary card** beside the pickers (about 330 px): a headline like "Motorbike race on the Study Desk", the same chips, the grid dots and the screen diagram. The pickers already show the game and course, so the card does not repeat their art.
- **Remaining rows** as grouped columns beneath (for example RACE: length, rounds, CPU players; COURSE: width, toggles; DISPLAY: screen, map). Cursor order: Game, Course, then the columns left to right. Everything else behaves as in A, including the `•` markers, the description line, ready clearing and player badges.
- **Cost.** It uses about the same height as A, but it needs an icon for every game and an outline for every course, plus tile hit targets. Without art it looks empty and is worse than A. Limit each picker row to 6 tiles; with more choices use A.

### Choosing between A and A+
Build A unless the user has asked for A+. If you think A+ would be better, ask before building it. Do not switch silently: A+ changes how the lobby looks and costs extra art and code, so it is the user's call, and a short question costs little.

A+ is probably better when most of these are true:
- Game or course has 3 to 6 choices, and an icon or outline exists (or can be generated from existing data) for each.
- Those two choices are the main decisions and change between rounds.
- Younger or casual players are involved, who recognise pictures faster than words.
- A has to be squeezed to fit, or the Game and Course rows look dull compared with the rest.

When you ask, say why in one or two sentences and name the difference, for example: "This game has 5 modes and 4 courses that already have art. Picture pickers for Game and Course (A+) would be quicker for kids to read than text rows (A). Do you want A+, or should I stay with A?" Ask once. If the user says no, stay on A and do not ask again in this project. If you cannot get an answer, build A.

## 5. Starting
- Start automatically when every player who has joined is ready, after a short cancellable grace period (about 2.5 s) in which a new join or an un-ready cancels the start. Ignore detected pads that have not joined; the player count comes from who joined.
- Then run a countdown with everybody lined up on one start line. Hold the countdown if a joined player's device is missing.

## 6. During play
- All screens show all players (name tags, colours) on the same course (shared seed). Split-screen is equal vertical panes with per-pane HUD, level, and a progress marker for every player.
- Pause with Start or Esc from any device, including during the countdown. Say who paused ("Paused by Ava (Controller 2)"). If the player has no name use "Player N", and if the device has not joined use "Controller N" or "Keyboard". The settings screen shows who opened it the same way. The pause menu must be navigable with the pad (up/down, A select, B resume). Pause automatically if a joined device disconnects.
- When a player is out (died, eaten) hold a visible overlay and the full animation before moving on. Do not end the round until those animations have finished.

## 7. Names, saved players and profiles
- Saved names live in local storage (most recent first). Settings > Players lists every saved name with its stats and a Delete button per name (two-click confirm; delete the name and its profile). Provide "Delete all".
- Profile per name: `{v, dist, races, fin, eaten, overall, wins:{<level>:n}}`. At the end of each round: add distance, count the race, count a yeti death, count an overall win and a class win when the winner finished and more than one player raced. Only named players get a profile. Keep `v` so the structure can be migrated later (for example Grand Prix handicaps).

## 8. Fairness for mixed ages and skill
- Difficulty is per player (assists, crash penalty, catch-up speed, enemy speed), not global.
- Show an overall leaderboard plus one per level, so strong players can still win their own class. Show results when everyone is finished or out, or a timeout after the first finisher, and display that countdown on the racing screens.

## 9. Settings page
Use a category rail plus a scrolling panel (see the universal settings UI skill): Gameplay (enemy behaviour), Players (level explanations, saved players), Controls (controller and keyboard table), Controllers (detected pads), Appearance (theme, accent, density), About (build stamp, roadmap, limitations). It must be fully usable with a gamepad: up/down move, left/right adjust sliders and selects, A activates, B or Start closes. Destructive buttons need an in-page two-click confirm (do not rely on `confirm()`, which can be blocked in embedded pages).

## Checklist
- [ ] Only detected controllers listed; header says "active"
- [ ] Join by button, fixed slot colours with gaps
- [ ] Name (wheel or list), level, ready, per device
- [ ] Round options grouped (option A) with a live preview card, `•` on changed values and a description line
- [ ] Preview card laid out top to bottom, nothing pinned to the bottom edge; checked in every screen mode, with the most chips on, at normal and compact sizes
- [ ] Any change to a round option clears every Ready
- [ ] Option A+ (picture pickers) used only after the user agreed to it
- [ ] Auto-start when all joined are ready
- [ ] Pause and settings show who opened them
- [ ] Disconnect pauses; animations finish before results
- [ ] Per-level leaderboards and saved-player stats
- [ ] Settings usable with a gamepad
