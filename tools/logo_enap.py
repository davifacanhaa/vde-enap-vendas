# Gera logo provisória "VDE ENAP" a partir de uma logo "VDE ENAM": troca o glifo M (letra mais à direita
# dentro da pílula) por um P em Poppins, esticado para a largura da fonte da logo, e recentraliza as letras.
# uso: python3 logo_enap.py entrada.svg saida.svg COR_DAS_LETRAS
import re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
src, out, color = sys.argv[1:4]
FONT = '/Users/davifacanha/vde-enap-vendas/tools/fonts/poppins-800.ttf'

def bbox(d):
    toks = re.findall(r'[MLHVCZmlhvcz]|-?\d*\.?\d+', d); x = y = 0; xs = []; ys = []; cmd = None; i = 0
    while i < len(toks):
        t = toks[i]
        if re.match(r'[A-Za-z]', t): cmd = t; i += 1
        if cmd in 'Zz': continue
        n = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6}[cmd.upper()]
        v = [float(a) for a in toks[i:i + n]]; i += n; rel = cmd.islower()
        if cmd.upper() in 'ML': x, y = (x + v[0], y + v[1]) if rel else v; xs.append(x); ys.append(y)
        elif cmd.upper() == 'H': x = x + v[0] if rel else v[0]; xs.append(x)
        elif cmd.upper() == 'V': y = y + v[0] if rel else v[0]; ys.append(y)
        else:
            pts = [(v[k], v[k + 1]) for k in (0, 2, 4)]
            if rel: pts = [(x + a, y + b) for a, b in pts]
            xs += [p[0] for p in pts]; ys += [p[1] for p in pts]; x, y = pts[-1]
    return min(xs), max(xs), min(ys), max(ys)

s = open(src).read()
pat = re.compile(r'<path d="([^"]+)" fill="%s"/>' % re.escape(color))
letters = [(m.group(0), m.group(1), bbox(m.group(1))) for m in pat.finditer(s)]
assert len(letters) == 4, len(letters)
letters.sort(key=lambda l: l[2][0])
E, M = letters[0], letters[-1]
top, bot = min(l[2][2] for l in letters), max(l[2][3] for l in letters)
left, right = E[2][0], M[2][1]
f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap()
def gb(ch):
    bp = BoundsPen(gs); gs[cmap[ord(ch)]].draw(bp); return bp.bounds
x0, y0, x1, y1 = gb('P'); ex0, ey0, ex1, ey1 = gb('E')
k = (bot - top) / (y1 - y0)
logo_e_ratio = (E[2][1] - E[2][0]) / (E[2][3] - E[2][2])
sx = k * (logo_e_ratio / ((ex1 - ex0) / (ey1 - ey0)))
start = M[2][0]; pw = (x1 - x0) * sx
shift = ((right - left) - (start + pw - left)) / 2
sp = SVGPathPen(gs); g = gs[cmap[ord('P')]]
g.draw(TransformPen(sp, (sx, 0, 0, -k, start - x0 * sx, bot + y0 * k)))
s = s.replace(M[0], f'<path d="{sp.getCommands()}" fill="{color}"/>')
s = pat.sub(lambda m: f'<g transform="translate({shift:.3f} 0)">{m.group(0)}</g>', s)
open(out, 'w').write(s)
print(out, 'ok')
