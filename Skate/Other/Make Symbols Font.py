"""Builds Assets/Fonts/PixelFontSymbols.ttf: the punctuation, symbols and arrows that PixelFont.ttf does not have
(PixelFont has only 0-9, A-Z, a-z). Same grid as PixelFont: 8 pixels per em, 1 pixel = 125 units, row 0 = top of the capitals, row 7 = the baseline.
The game uses it as the second font:  font-family: PixelFont, PixelFontSymbols, monospace
Edit the pictures below ('#' = pixel, every glyph is 8 rows) and run:  python "Other/Make Symbols Font.py"   then  python "Other/Update Embed.py"
Needs:  pip install fonttools"""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

G = {}
def g(chars, *rows):
    rows = list(rows)
    assert len(rows) == 8, chars
    w = max(len(r) for r in rows)
    G[chars] = [r.ljust(w, '.') for r in rows]

g('.',  '..', '..', '..', '..', '..', '..', '##', '##')
g(',',  '..', '..', '..', '..', '..', '##', '##', '#.')
g(':',  '..', '..', '##', '##', '..', '..', '##', '##')
g(';',  '..', '..', '##', '##', '..', '##', '##', '#.')
g('!',  '##', '##', '##', '##', '##', '..', '##', '##')
g('|',  '##', '##', '##', '##', '##', '##', '##', '##')
g("'’‘", '##', '##', '##', '..', '..', '..', '..', '..')
g('"“”', '##.##', '##.##', '##.##', '.....', '.....', '.....', '.....', '.....')
g('?',  '.#####.', '##...##', '.....##', '...###.', '..##...', '..##...', '.......', '..##...')
g('-–—', '.....', '.....', '.....', '#####', '#####', '.....', '.....', '.....')
g('_',  '........', '........', '........', '........', '........', '........', '........', '########')
g('+',  '......', '..##..', '..##..', '######', '######', '..##..', '..##..', '......')
g('=',  '......', '......', '######', '######', '......', '######', '######', '......')
g('/',  '....##', '....##', '...##.', '..##..', '..##..', '.##...', '##....', '##....')
g('\\', '##....', '##....', '.##...', '..##..', '..##..', '...##.', '....##', '....##')
g('([{', '.##', '##.', '##.', '##.', '##.', '##.', '##.', '.##')
g(')]}', '##.', '.##', '.##', '.##', '.##', '.##', '.##', '##.')
g('<',  '.....', '...##', '..##.', '.##..', '.##..', '..##.', '...##', '.....')
g('>',  '.....', '##...', '.##..', '..##.', '..##.', '.##..', '##...', '.....')
g('&',  '.####..', '##..##.', '.####..', '..##...', '.####.#', '##..###', '##...##', '.#####.')
g('%',  '##...##', '##..##.', '...##..', '..##...', '.##....', '##..##.', '##...##', '.......')
g('#',  '.......', '.##.##.', '#######', '.##.##.', '.##.##.', '#######', '.##.##.', '.......')
g('@',  '.#####.', '##...##', '##.####', '##.#.##', '##.####', '##.....', '##...##', '.#####.')
g('$',  '..##..', '.#####', '##.#..', '.####.', '..#.##', '#####.', '..##..', '......')
g('*',  '.....', '#.#.#', '.###.', '#####', '.###.', '#.#.#', '.....', '.....')
g('^',  '..#..', '.###.', '##.##', '.....', '.....', '.....', '.....', '.....')
g('~',  '......', '......', '......', '.##..#', '#..##.', '......', '......', '......')
g('`',  '##.', '.##', '...', '...', '...', '...', '...', '...')
g('·',  '..', '..', '..', '##', '##', '..', '..', '..')
g('•',  '....', '....', '.##.', '####', '####', '.##.', '....', '....')
g('…',  '........', '........', '........', '........', '........', '........', '##.##.##', '##.##.##')
g('↑',  '...##...', '..####..', '.######.', '...##...', '...##...', '...##...', '...##...', '...##...')
g('↓',  '...##...', '...##...', '...##...', '...##...', '...##...', '.######.', '..####..', '...##...')
g('→',  '........', '....##..', '.....##.', '########', '########', '.....##.', '....##..', '........')
g('←',  '........', '..##....', '.##.....', '########', '########', '.##.....', '..##....', '........')

UNIT = 125
def build(path):
    names, cmap, glyphs, adv = ['.notdef'], {}, {}, {}
    def outline(rows):
        pen = TTGlyphPen(None)
        for r, row in enumerate(rows):
            c = 0
            while c < len(row):
                if row[c] == '#':
                    e = c
                    while e < len(row) and row[e] == '#': e += 1
                    y1 = (8 - r) * UNIT; y0 = y1 - UNIT - 1          # 1 unit of overlap: no seams between rows
                    pen.moveTo((c * UNIT, y0)); pen.lineTo((c * UNIT, y1)); pen.lineTo((e * UNIT, y1)); pen.lineTo((e * UNIT, y0)); pen.closePath()
                    c = e
                else:
                    c += 1
        return pen.glyph()
    empty = TTGlyphPen(None).glyph()
    glyphs['.notdef'] = outline(['#######.'] + ['#.....#.'] * 6 + ['#######.']); adv['.notdef'] = 8 * UNIT
    for chars, rows in G.items():
        name = 'u%04X' % ord(chars[0])
        names.append(name); glyphs[name] = outline(rows); adv[name] = (len(rows[0]) + 1) * UNIT
        for ch in chars: cmap[ord(ch)] = name
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (adv[n], 0) for n in names})
    fb.setupHorizontalHeader(ascent=1000, descent=-125)
    fb.setupNameTable({'familyName': 'PixelFontSymbols', 'styleName': 'Regular'})
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=-125, usWinAscent=1000, usWinDescent=125, sxHeight=750, sCapHeight=1000)
    fb.setupPost()
    fb.save(path)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'Fonts', 'PixelFontSymbols.ttf')
    build(out); print('written', os.path.normpath(out))
