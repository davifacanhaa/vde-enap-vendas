# Adapta o print do cronograma do ENAM para o ENAP:
# - troca Penal/Empresarial por Direitos Humanos/Direito Digital
# - semana passa a começar em 28/12 (28, 29, 30, 31/dez e 01, 02, 03/jan)
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
F = '/Users/davifacanha/vde-enap-vendas/tools/fonts/poppins-%d.ttf'
INICIO = '28/12'
im = Image.open(src).convert('RGBA'); d = ImageDraw.Draw(im)
px = lambda x, y: im.getpixel((x, y))
def font(w, s): return ImageFont.truetype(F % w, s)
def wipe(box, sample): d.rectangle(box, fill=px(*sample))
def text(xy, s, w, size, color, anchor='ls'): d.text(xy, s, font=font(w, size), fill=color, anchor=anchor)
def color_at(box):
    reg = im.crop(box).convert('RGB'); return min(reg.get_flattened_data(), key=sum)
def circle(cx, cy, r, fill):
    k = 4; S = (2 * r + 4) * k
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((2 * k, 2 * k, S - 2 * k, S - 2 * k), fill=255)
    m = m.resize((2 * r + 4, 2 * r + 4), Image.LANCZOS)
    im.paste(Image.new('RGBA', m.size, fill), (cx - r - 2, cy - r - 2), m)
def gradwipe(x0, x1, y0, y1):
    # apaga texto sobre gradiente: cada linha é interpolada entre as cores das bordas
    for y in range(y0, y1 + 1):
        a, b = px(x0, y), px(x1, y)
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            im.putpixel((x, y), tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(4)))

# --- cabeçalho
hc = color_at((173, 50, 300, 68))
wipe((170, 40, 470, 72), (480, 56)); text((173, 66), f'Cronograma - Início em {INICIO}', 400, 18, hc)
pill = px(180, 170)
wipe((165, 140, 330, 200), (165, 120))
d.rounded_rectangle((173, 147, 323, 193), radius=23, fill=pill)
d.text((248, 170), f'Início-{INICIO}', font=font(500, 19), fill=(255, 255, 255), anchor='mm')

# --- etiquetas de data dos 7 cards
BADGES = [  # (centro x, linha y do número, linha y do mês, novo número, novo mês)
    (684, 260, 298, '28', 'dezembro'), (1079, 260, 298, '29', 'dezembro'), (1474, 260, 298, '30', 'dezembro'),
    (288, 766, 804, '31', 'dezembro'), (683, 766, 804, '01', 'janeiro'), (1078, 766, 804, '02', 'janeiro'), (1474, 766, 804, '03', 'janeiro'),
]
for cx, yn, ym, n, mes in BADGES:
    gradwipe(cx - 30, cx + 30, yn - 18, yn + 18)
    gradwipe(cx - 52, cx + 52, ym - 9, ym + 10)
    text((cx, yn), n, 600, 40, (255, 255, 255), 'mm')
    text((cx, ym), mes, 400, 18, (255, 255, 255), 'mm')

# --- calendário: tira o destaque de 21-27 e destaca 28-31, 1, 2, 3
COLS = [62, 109, 156, 204, 251, 299, 346]; R4, R5, R6 = 521, 571, 621
CIRC = (223, 220, 253, 255); NUM_HL = (35, 31, 66, 255); NUM = (17, 17, 17, 255); BG = (255, 255, 255, 255)
def cell(cx, cy, s, hl, cor=None):
    if hl: circle(cx, cy, 19, CIRC)
    else: d.rectangle((cx - 23, cy - 23, cx + 23, cy + 23), fill=BG)
    text((cx, cy), s, 500, 14 if hl else 13, cor or (NUM_HL if hl else NUM), 'mm')
for i, n in enumerate(['21', '22', '23', '24', '25', '26']): cell(COLS[i + 1], R4, n, False)
cell(COLS[0], R5, '27', False)
for i, n in enumerate(['28', '29', '30', '31', '1', '2']): cell(COLS[i + 1], R5, n, True)
cell(COLS[0], R6, '3', True)

# --- quinta: Penal -> Direitos Humanos / sábado: Empresarial -> Direito Digital
t1 = color_at((43, 846, 90, 862)); t2 = color_at((88, 876, 190, 892))
wipe((40, 838, 380, 900), (300, 850))
d.rounded_rectangle((44, 870, 68, 894), radius=6, outline=(214, 213, 221), width=2)
text((43, 858), 'Direitos Humanos', 500, 15, t1)
text((89, 887), 'Dignidade da Pessoa Humana', 400, 15, t2)
wipe((830, 838, 1170, 920), (1100, 850))
d.rounded_rectangle((834, 870, 858, 894), radius=6, outline=(214, 213, 221), width=2)
text((833, 858), 'Direito Digital', 500, 15, t1)
text((878, 887), 'Proteção de Dados Pessoais', 400, 15, t2)
im.convert('RGB').save(out, 'WEBP', quality=90)
