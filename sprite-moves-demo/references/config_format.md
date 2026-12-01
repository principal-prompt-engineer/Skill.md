# Formats

## Sprite sheet
A PNG grid. One animation per row, frames left to right, every cell the same size. Transparent background. Frames should share a baseline (feet at the same y) so the loop does not jitter.

## Metadata JSON (`--meta`)
```json
{
  "cell": [144, 144],
  "sheet": {"pad": 0, "margin": 0, "pixelated": false},
  "animations": {
    "idle": {"row": 0, "frames": 6, "fps": 4,  "loop": true},
    "jump": {"row": 1, "frames": 3, "fps": 10, "loop": false}
  }
}
```
- `cell`: width and height of one frame in pixels.
- `row`: zero-based row index from the top. `frames`: how many cells are used in that row.
- `fps`: playback speed. `loop`: false makes the card play once and hold the last frame.
- `sheet.pad`: gap between cells. `sheet.margin`: border around the whole sheet.

If there is no metadata, pass `--cell W H` and the builder treats the sheet as a plain grid (`row_0`, `row_1`, ...).

## Config JSON (`--config`)
Top level keys: `title`, `subtitle`, `footer`, `bg` (`sky`, `checker`, `none`, `dark`, or any CSS background), optional `cell`/`sheet`/`animations` (override the metadata), and `groups`.

`groups`: a list of `{ "title": "...", "cards": [ ... ] }`.

Card fields:

| field | meaning |
|---|---|
| `title` | heading on the card |
| `anim` | animation name from the metadata (or give `row` yourself) |
| `keys` | array of key-cap labels, or a string note |
| `desc` | one-line description |
| `note` | small extra line (optional) |
| `from`, `count` | show only these frames of the animation |
| `fps` | override the animation's speed |
| `once` | true plays once and holds the last frame; click the card to replay |
| `row`, `frames` | set directly instead of using `anim` |
| `rule` | when the card lights up (below) |

### Rules
```json
{"all":[["ArrowLeft","KeyA","ArrowRight","KeyD"],["ShiftLeft","ShiftRight"]],"not":[["ArrowDown","KeyS"]]}
```
means: (any of the first group) AND (any of the second group) AND NOT (any of the not-group).
- `{"none": true}`: nothing is pressed (idle).
- `{"double": ["Space","KeyW"], "window": 600, "hold": 500}`: a double tap.
- No `rule`: the card never lights up (use for automatic animations).

## Example
`example_andrew_config.json` and `example_andrew_sheet.json` describe a 26-animation platformer character: movement, air moves, attacks, reactions. Build it with:
```bash
python scripts/build_moves_page.py --sheet andrew_spritesheet.png --meta references/example_andrew_sheet.json --config references/example_andrew_config.json --out moves.html --strict
```
(The sheet image is not bundled; use `scripts/make_demo_sheet.py` to make a stand-in sheet and try the pipeline.)
