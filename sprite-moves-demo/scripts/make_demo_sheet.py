#!/usr/bin/env python3
"""Make a tiny stand-in sprite sheet (coloured squares with frame numbers) to test the pipeline without art.
  make_demo_sheet.py OUT.png OUT.json [--cell 64]"""
import sys, json
from PIL import Image, ImageDraw
out, meta = sys.argv[1], sys.argv[2]; cell = int(sys.argv[sys.argv.index('--cell') + 1]) if '--cell' in sys.argv else 64
A = {'idle': (4, 4, True), 'walk': (6, 10, True), 'run': (6, 14, True), 'jump': (3, 8, False), 'attack': (5, 12, False)}
cols = max(v[0] for v in A.values()); im = Image.new('RGBA', (cols * cell, len(A) * cell), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = {'cell': [cell, cell], 'animations': {}}
for r, (k, (n, fps, loop)) in enumerate(A.items()):
    for i in range(n):
        x, y = i * cell, r * cell; sway = int(8 * (i / max(1, n - 1) - .5) * 2)
        d.rounded_rectangle([x + 14 + sway, y + 10, x + cell - 14 + sway, y + cell - 6], 8, fill=(60 + r * 30, 140, 220 - r * 25, 255), outline=(20, 24, 34, 255), width=3)
        d.text((x + cell // 2 - 4 + sway, y + cell // 2 - 6), str(i + 1), fill=(255, 255, 255, 255))
    m['animations'][k] = {'row': r, 'frames': n, 'fps': fps, 'loop': loop}
im.save(out); json.dump(m, open(meta, 'w'), indent=2); print('wrote', out, meta)
