#!/usr/bin/env python3
"""Build a self-contained "moves and controls" demo page for any sprite sheet.

  build_moves_page.py --sheet sheet.png [--meta sheet.json] [--config moves.json] --out page.html
                      [--title T] [--subtitle S] [--bg sky|checker|none|<css>] [--pixelated]
                      [--cell W H] [--max-card-width 150] [--strict]

Inputs
  sheet : PNG grid. Frames run left to right, one animation per row.
  meta  : JSON {"cell":[w,h], "animations":{name:{"row":0,"frames":6,"fps":10,"loop":true}}, "sheet":{"pad":0,"margin":0}}
  config: JSON with title/subtitle/footer and groups -> cards (see references/config_format.md).
          Without a config, one card per animation is generated (no key hints).
Output: one HTML file, no external requests. The sheet is embedded as a data: URI."""
import argparse, base64, io, json, os, sys
from PIL import Image

BG = {'sky': 'background:linear-gradient(#bfe3ff,#e9f6ff)',
      'checker': 'background:repeating-conic-gradient(#d9e2ee 0 25%,#f4f7fb 0 50%) 0 0/16px 16px',
      'none': 'background:transparent',
      'dark': 'background:#1b2330'}

def die(msg):
    print('ERROR: ' + msg, file=sys.stderr); sys.exit(1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sheet', required=True); ap.add_argument('--meta'); ap.add_argument('--config'); ap.add_argument('--out', required=True)
    ap.add_argument('--title'); ap.add_argument('--subtitle'); ap.add_argument('--bg', default=None)
    ap.add_argument('--pixelated', action='store_true'); ap.add_argument('--cell', nargs=2, type=int)
    ap.add_argument('--max-card-width', type=int, default=150); ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    im = Image.open(a.sheet).convert('RGBA')
    meta = json.load(open(a.meta)) if a.meta else {}
    cfg = json.load(open(a.config)) if a.config else {}
    # --- merge: config wins over meta ---
    cfg.setdefault('animations', {}); [cfg['animations'].setdefault(k, v) for k, v in (meta.get('animations') or {}).items()]
    cell = a.cell or cfg.get('cell') or meta.get('cell')
    if not cell: die('cell size unknown: pass --cell W H, or put "cell":[w,h] in the meta or config JSON')
    cfg['cell'] = [int(cell[0]), int(cell[1])]
    sh = dict(meta.get('sheet') or {}); sh.update(cfg.get('sheet') or {}); cfg['sheet'] = sh
    if a.pixelated: sh['pixelated'] = True
    if a.title: cfg['title'] = a.title
    if a.subtitle: cfg['subtitle'] = a.subtitle
    cfg.setdefault('title', 'Sprite demo')
    # --- infer animations when none given (plain grid) ---
    cw, ch = cfg['cell']; pad = sh.get('pad', 0); mar = sh.get('margin', 0)
    if not cfg['animations']:
        cols = (im.width - 2 * mar + pad) // (cw + pad); rows = (im.height - 2 * mar + pad) // (ch + pad)
        for r in range(rows): cfg['animations']['row_%d' % r] = {'row': r, 'frames': cols, 'fps': 8, 'loop': True}
        print('note: no animations given, treating the sheet as a plain grid (%d rows x %d columns)' % (rows, cols))
    # --- default cards ---
    if not cfg.get('groups'):
        cfg['groups'] = [{'title': 'Animations', 'cards': [
            {'title': k.replace('_', ' ').title(), 'anim': k, 'desc': '%d frames at %s fps' % (v.get('frames', 1), v.get('fps', 8))}
            for k, v in cfg['animations'].items()]}]
    # --- validate ---
    problems = []
    for g in cfg['groups']:
        for c in g.get('cards', []):
            A = cfg['animations'].get(c.get('anim'), {})
            if c.get('anim') and c['anim'] not in cfg['animations'] and c.get('row') is None:
                problems.append('card "%s": unknown animation "%s"' % (c.get('title'), c.get('anim'))); continue
            row = c['row'] if c.get('row') is not None else A.get('row', 0); frm = c.get('from', 0)
            cnt = c['count'] if c.get('count') is not None else (c.get('frames') if c.get('frames') is not None else A.get('frames', 1) - frm)
            need_w = mar + (frm + cnt) * (cw + pad) - pad + mar; need_h = mar + (row + 1) * (ch + pad) - pad + mar
            if cnt < 1: problems.append('card "%s": no frames' % c.get('title'))
            if need_w > im.width or need_h > im.height:
                problems.append('card "%s": needs %dx%d px but the sheet is %dx%d' % (c.get('title'), need_w, need_h, im.width, im.height))
    for p in problems: print('WARNING: ' + p, file=sys.stderr)
    if problems and a.strict: die('validation failed (--strict)')
    # --- embed ---
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    data = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    bg = a.bg or cfg.get('bg') or 'sky'; canvasbg = BG.get(bg, 'background:' + bg) + (';image-rendering:pixelated' if sh.get('pixelated') else '')
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'moves_template.html'), encoding='utf-8').read()
    cj = json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/')
    html = (tpl.replace('__TITLE__', cfg['title'].replace('<', '&lt;')).replace('__MAXW__', str(a.max_card_width))
            .replace('__CANVASBG__', canvasbg).replace('__CONFIG__', cj).replace('__SHEET__', data))
    open(a.out, 'w', encoding='utf-8').write(html)
    n = sum(len(g.get('cards', [])) for g in cfg['groups'])
    print('wrote %s  (%d KB, %d cards, %d groups, cell %dx%d)' % (a.out, len(html) // 1024, n, len(cfg['groups']), cw, ch))

if __name__ == '__main__': main()
