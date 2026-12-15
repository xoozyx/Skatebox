"""Rebuilds the generated parts of index.html from the files in Assets/:
  1. const EMB=...          the embedded copies of every PNG (so index.html also works when double-clicked)
  2. the @font-face line      the fonts in Assets/Fonts/ (PixelFont.ttf + PixelFontSymbols.ttf, see Other/Make Symbols Font.py)
  3. const PLAYER_OPTS=...  how many options each player layer has (Haircut 01, 02, ... Pants, Shirt, Hat, Skateboard)
Run:  python "Other/Update Embed.py"   (Other/Serve.py does this automatically every time it starts)
Add a new option by putting e.g. 'Haircut 07 Front.png' and 'Haircut 07 Back.png' in Assets/Player/Player Front/ and Player Back/, then run this."""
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

def item_names(assets, decor=False):  # Assets/Items/<n>.png. With '<n> Front.png' / '<n> Back.png' in the Player folders it is an item you can pick up and equip (ITEM_NAMES); without them it is decor: it only lies in the level and cannot be picked up (DECOR_NAMES)
    names = []
    for f in sorted(glob.glob(os.path.join(assets, 'Items', '*.png'))):
        n = os.path.splitext(os.path.basename(f))[0]
        equip = all(os.path.exists(os.path.join(assets, 'Player', 'Player ' + s, '%s %s.png' % (n, s))) for s in ('Front', 'Back')) or bool(item_states(assets, n))
        if equip != decor:
            names.append(n)
    return names

def item_states(assets, n):  # an item with states: '<n> <State> Front.png' + '<n> <State> Back.png' (umbrella: Closed / Opened) instead of '<n> Front.png'
    states = []
    for f in sorted(glob.glob(os.path.join(assets, 'Player', 'Player Front', glob.escape(n) + ' * Front.png'))):
        st = os.path.basename(f)[len(n) + 1:-len(' Front.png')]
        if os.path.exists(os.path.join(assets, 'Player', 'Player Back', '%s %s Back.png' % (n, st))):
            states.append(st)
    return states

def npc_names(assets):  # NPCs: Assets/Npc/<name> Front.png + <name> Back.png (names starting with Shopkeeper or Townfolk)
    names = []
    for f in sorted(glob.glob(os.path.join(assets, 'Npc', '* Front.png'))):
        n = os.path.basename(f)[:-len(' Front.png')]
        if os.path.exists(os.path.join(assets, 'Npc', n + ' Back.png')):
            names.append(n)
        else:
            print("warning: NPC '%s' has no '%s Back.png', skipped" % (n, n))
    return names

def goods_txt(folder):  # Data/Skateshop Goods.txt (shop names and prices), embedded so a double-clicked index.html shows the names too
    path = os.path.join(folder, 'Data', 'Skateshop Goods.txt')
    return open(path, encoding='utf-8-sig').read() if os.path.exists(path) else ''

def update(folder=None):
    folder = folder or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the project folder (this file is in Other/)
    html = os.path.join(folder, 'index.html')
    assets = os.path.join(folder, 'Assets')
    files = sorted(glob.glob(os.path.join(assets, '*.png'))) + sorted(glob.glob(os.path.join(assets, 'Levels', '**', '*.png'), recursive=True)) + sorted(glob.glob(os.path.join(assets, 'Player', '**', '*.png'), recursive=True)) + sorted(glob.glob(os.path.join(assets, 'GUI', '*.png'))) + sorted(glob.glob(os.path.join(assets, 'Vehicles', '*.png'))) + sorted(glob.glob(os.path.join(assets, 'Items', '*.png'))) + sorted(glob.glob(os.path.join(assets, 'Npc', '*.png')))
    d = {os.path.relpath(f, assets).replace(os.sep, '/'): 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode() for f in files}
    def face(name, fn):
        path = os.path.join(assets, 'Fonts', fn)
        if not os.path.exists(path): return ''
        b64 = base64.b64encode(open(path, 'rb').read()).decode()
        return '@font-face{font-family:%s;src:url(Assets/Fonts/%s) format("truetype"),url(data:font/ttf;base64,%s) format("truetype");font-weight:100 900;font-display:block}' % (name, fn, b64)
    new = {'@font-face{font-family:PixelFont;': face('PixelFont', 'PixelFont.ttf') + face('PixelFontSymbols', 'PixelFontSymbols.ttf'),
           'const EMB=': 'const EMB=' + json.dumps(d, separators=(',', ':')) + ';',
           'const ITEM_NAMES=': 'const ITEM_NAMES=' + json.dumps(item_names(assets), separators=(',', ':')) + '; // the items: written by Update Embed.py from the files in Assets/Items/ (each needs \'<name> Front.png\' and \'<name> Back.png\' in Assets/Player/Player Front / Player Back)',
           'const ITEM_STATES=': 'const ITEM_STATES=' + json.dumps({n: item_states(assets, n) for n in item_names(assets) if item_states(assets, n)}, separators=(',', ':')) + '; // items with states (\'<name> <State> Front.png\' / Back): written by Update Embed.py; E switches between them, the first one is how you get it',
           'const DECOR_NAMES=': 'const DECOR_NAMES=' + json.dumps(item_names(assets, True), separators=(',', ':')) + '; // decor: written by Update Embed.py from the files in Assets/Items/ that have NO Front/Back files in Assets/Player (they only lie in the level and cannot be picked up; place them in LOCS.<loc>.items as {k:Box 01 (in quotes),x,y})',
           'const NPC_NAMES=': 'const NPC_NAMES=' + json.dumps(npc_names(assets), separators=(',', ':')) + '; // the NPCs: written by Update Embed.py from the files in Assets/Npc/ (\'<name> Front.png\' + \'<name> Back.png\'; names starting with Shopkeeper or Townfolk)',
           'const GOODS_TXT=': 'const GOODS_TXT=' + json.dumps(goods_txt(folder), ensure_ascii=False) + '; // copy of Data/Skateshop Goods.txt written by Update Embed.py: used when the file cannot be read (index.html double-clicked, or the data folder missing on the host)',
           'const PLAYER_OPTS=': 'const PLAYER_OPTS=' + json.dumps(player_opts(assets), separators=(',', ':')) + '; // how many options each layer has: written by Update Embed.py from the files in Assets/Player/'}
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
