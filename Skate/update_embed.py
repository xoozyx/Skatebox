"""Rebuilds the embedded image copies (const EMB=...) in index.html from assets/ and assets/levels/.
Run:  python update_embed.py   (serve.py does this automatically every time it starts)"""
import base64, glob, json, os, sys

def update(folder=None):
    folder = folder or os.path.dirname(os.path.abspath(__file__))
    html = os.path.join(folder, 'index.html')
    assets = os.path.join(folder, 'assets')
    files = sorted(glob.glob(os.path.join(assets, '*.png'))) + sorted(glob.glob(os.path.join(assets, 'levels', '**', '*.png'), recursive=True))
    d = {os.path.relpath(f, assets).replace(os.sep, '/'): 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode() for f in files}
    new = 'const EMB=' + json.dumps(d, separators=(',', ':')) + ';'
    text = open(html, encoding='utf-8').read()
    lines = text.split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith('const EMB='))
    if lines[i] == new:
        return False
    lines[i] = new
    open(html, 'w', encoding='utf-8').write('\n'.join(lines))
    return True

if __name__ == '__main__':
    print('index.html updated' if update() else 'already up to date')
