"""Rebuilds the generated parts of index.html from the files in assets/:
  1. const EMB=...          the embedded copies of every PNG (so index.html also works when double-clicked)
  2. const PLAYER_OPTS=...  how many options each player layer has (Haircut 01, 02, ... Pants, Shirt, Hat, Skateboard)
Run:  python update_embed.py   (serve.py does this automatically every time it starts)
Add a new option by putting e.g. 'Haircut 07 Front.png' and 'Haircut 07 Back.png' in assets/Player/Player Front/ and Player Back/, then run this."""
import base64, glob, json, os, re, sys

CATS = {'haircut': 'Haircut', 'pants': 'Pants', 'shirt': 'Shirt', 'hat': 'Hat', 'board': 'Skateboard Ride Horizontal'}

def player_opts(assets):
    opts = {}
    for key, name in CATS.items():
        counts = []
        for side in ('Front', 'Back'):
            n = 0
            while os.path.exists(os.path.join(assets, 'Player', 'Player ' + side, '%s %02d %s.png' % (name, n + 1, side))):
                n += 1
            counts.append(n)
        if counts[0] != counts[1]:
            print('warning: %s has %d Front but %d Back files, using %d' % (name, counts[0], counts[1], min(counts)))
        opts[key] = min(counts)
    return opts

def update(folder=None):
    folder = folder or os.path.dirname(os.path.abspath(__file__))
    html = os.path.join(folder, 'index.html')
    assets = os.path.join(folder, 'assets')
    files = sorted(glob.glob(os.path.join(assets, '*.png'))) + sorted(glob.glob(os.path.join(assets, 'levels', '**', '*.png'), recursive=True)) + sorted(glob.glob(os.path.join(assets, 'Player', '**', '*.png'), recursive=True)) + sorted(glob.glob(os.path.join(assets, 'GUI', '*.png'))) + sorted(glob.glob(os.path.join(assets, 'Vehicles', '*.png')))
    d = {os.path.relpath(f, assets).replace(os.sep, '/'): 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode() for f in files}
    new = {'const EMB=': 'const EMB=' + json.dumps(d, separators=(',', ':')) + ';',
           'const PLAYER_OPTS=': 'const PLAYER_OPTS=' + json.dumps(player_opts(assets), separators=(',', ':')) + '; // how many options each layer has: written by update_embed.py from the files in assets/Player/'}
    text = open(html, encoding='utf-8').read()
    lines = text.split('\n')
    changed = False
    for prefix, line in new.items():
        i = next(k for k, l in enumerate(lines) if l.startswith(prefix))
        if lines[i] != line:
            lines[i] = line
            changed = True
    if changed:
        open(html, 'w', encoding='utf-8').write('\n'.join(lines))
    return changed

if __name__ == '__main__':
    print('index.html updated' if update() else 'already up to date')
