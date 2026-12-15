# Página de vendas VDE ENAP
# Base: HTML real de metodovde.com.br/concursos/enam (ref/stripped.html, sem scripts) + CSS compilado do site.
# Este script troca a copy para o ENAP, monta os cards de preço, o FAQ e os modais, e gera site/index.html.
# Rodar: python3 build.py
import re, json, html as H
from bs4 import BeautifulSoup

ROOT = '/Users/davifacanha/vde-enap-vendas'
SITE = 'https://metodovde.com.br'

# ======================================================================
# CONFIG: tudo que muda com frequência fica aqui
# ======================================================================
OFERTAS = [
    {
        'id': '90d',
        'titulo': ('Turma', '90 Dias'),
        'selo': '1º ENAP',
        'fita': None,                      # texto da fita roxa em cima do card (None = sem fita)
        'parcelas': '12', 'parcela': '97,14', 'avista': '997',
        'checkout': 'https://pay.hotmart.com/L108958286Q?off=zqawk1ua',
        'itens': [
            'Cronograma de 90 dias com início em <strong>28/12/26</strong>',
            '<strong>Videoaulas atualizadas</strong> em blocos de 30 minutos',
            'Banco com <strong>+55.000 questões</strong> com gabarito comentado',
            '<strong>+5 simulados</strong> para testar o seu conhecimento',
            'Ferramenta Pergunte ao Professor',
            'vic.IA - A inteligência artificial do VDE',
            '<strong>Acesso até a prova</strong> (1º ENAP)',
        ],
    },
    {
        'id': 'anual',
        'titulo': ('Acesso', 'Anual'),
        'selo': '1º e 2º ENAP',
        'fita': 'Mais completo',
        'parcelas': '12', 'parcela': '194,57', 'avista': '1.997',
        'checkout': 'https://pay.hotmart.com/U108958319K?off=rmr3pvhz',
        'itens': [
            '<strong>Turma 90 Dias</strong> para o 1º ENAP, com início em <strong>28/12/26</strong>',
            '<strong>Turma Extensiva</strong> para o 2º ENAP',
            '<strong>Turma Intensiva</strong> para o 2º ENAP',
            '<strong>Videoaulas atualizadas</strong> em blocos de 30 minutos',
            'Banco com <strong>+55.000 questões</strong> com gabarito comentado',
            '<strong>+5 simulados</strong> para testar o seu conhecimento',
            'Ferramenta Pergunte ao Professor',
            'vic.IA - A inteligência artificial do VDE',
        ],
    },
]
# POST opcional com nome/email/telefone antes de ir pro checkout (vazio = não envia)
LEAD_ENDPOINT = ''

# Carreiras e vagas autorizadas (gráfico da 2ª dobra)
CARREIRAS = [
    ('Advogado da União', 50),
    ('Procurador da Fazenda Nacional', 50),
    ('Procurador Federal', 50),
    ('Procurador do Banco Central', 20),
]
DISCIPLINAS = [
    'Direito Constitucional', 'Direito Administrativo',
    'Teoria Geral do Direito, Políticas Públicas e Formação Humanística',
    'Direitos Humanos', 'Direito Processual Civil', 'Direito Civil', 'Direito Digital',
]
# professores do ENAM que não dão matéria do ENAP
PROFESSORES_FORA = ['Ernani Pinheiro', 'Geórgia Oliveira', 'Tales Batista', 'Vitória Solano']

TITLE = 'VDE ENAP: Preparatório para o Exame Nacional da Advocacia Pública | VDE Concursos'
DESC = ('Curso preparatório para o 1º ENAP, o Exame Nacional da Advocacia Pública: o método para ser '
        'habilitado na primeira edição mesmo começando do zero.')

ICONS = dict(l.split('|', 1) for l in open(f'{ROOT}/tools/icons.txt').read().strip().split('\n'))
def icon(name, cls='', size=None):
    s = ICONS[name]
    if size: s = s.replace('width="1em" height="1em"', f'width="{size}" height="{size}"')
    return s.replace('<svg ', f'<svg class="{cls}" aria-hidden="true" ', 1)

GRAD = 'bg-gradient-to-r from-[var(--color-from)] to-[var(--color-to)] bg-clip-text text-transparent'
def g(t): return f'<strong class="{GRAD}">{t}</strong>'

# ======================================================================
src = open(f'{ROOT}/ref/stripped.html', encoding='utf-8').read()
soup = BeautifulSoup(src, 'html.parser')
main = soup.find('main')
secs = main.find_all(recursive=False)
(s_hero, s_prova, s_procr, s_metodo, s_vic, s_mat, s_preco, s_compara,
 s_prof, s_faq, s_contato, s_blog) = secs

def cl(*cls, tag='div', exato=False):
    want = set(cls)
    return lambda t: t.name == tag and (set(t.get('class') or []) == want if exato else want <= set(t.get('class') or []))

def frag(h):
    return BeautifulSoup(h, 'html.parser')

# ---------------- HEAD ----------------
head = soup.head
for t in head.find_all(['title', 'meta', 'link']):
    if t.name == 'title' or (t.name == 'meta' and (t.get('property', '').startswith(('og:', 'twitter:')) or t.get('name', '').startswith('twitter:') or t.get('name') == 'description')) \
       or (t.name == 'link' and t.get('rel') and t.get('rel')[0] in ('canonical', 'apple-touch-icon')):
        t.decompose()
head.append(frag(f'''<title>{TITLE}</title>
<meta name="description" content="{H.escape(DESC)}"/>
<meta property="og:title" content="{TITLE}"/>
<meta property="og:description" content="{H.escape(DESC)}"/>
<meta property="og:site_name" content="Método VDE"/><meta property="og:locale" content="pt_BR"/><meta property="og:type" content="website"/>
<meta name="robots" content="noindex"/>
<link rel="stylesheet" href="/enap.css"/>'''))

# ---------------- FAIXA "OFERTAS": o site repete o item via JS; aqui repetimos no HTML (anima -50%) ----------------
mq = soup.find(cl('animate-marquee'))
item = str(mq.find('div', recursive=False))
mq.clear(); mq.append(frag(item * 30))

# ---------------- HEADER: tira "Verificar número" (modal só existe no site oficial) ----------------
for b in soup.find('header').find_all('button'):
    if b.find(class_=lambda c: c and 'trigger_verify_number' in c):
        b.decompose()

# ---------------- HERO ----------------
h1 = s_hero.find('h1')
spans = h1.find_all('span')
cls = spans[0]['class']
h1.clear()
h1.append(frag(f'O Método que vai te preparar para ser habilitado na<span class="{" ".join(cls)}"> 1ª edição do ENAP </span>'
               f'mesmo que você<span class="{" ".join(cls)}"> comece a estudar do zero</span>.'))
for a in s_hero.find_all('a', href='#purchase-section'):
    a.string = 'Entrar no VDE ENAP'

# ---------------- 2ª DOBRA: a prova ----------------
cols = s_prova.find(cl('flex-1')).parent
left, chart = cols.find_all(recursive=False)
h2 = left.find('h2'); gcls = ' '.join(h2.find('span')['class'])
h2.clear(); h2.append(frag(f'O ENAP é uma prova<span class="{gcls}"> inédita</span>: ninguém sabe ainda como vai ser a 1ª edição.'))
left.find('p').string = 'Mas você pode chegar pronto para qualquer cenário...'
ps = left.find(cl('space-y-4')).find_all('p')
B = 'class="text-text-primary font-semibold"'
novos = [
    f'O ENAP é o Exame Nacional da Advocacia Pública, criado pela AGU. É uma prova eliminatória que habilita '
    f'<strong {B}>bacharéis em Direito a se inscreverem nos concursos de Advogado da União, Procurador da Fazenda Nacional, '
    f'Procurador Federal e Procurador do Banco Central</strong>.',
    f'É uma prova com <strong {B}>pelo menos 60 questões objetivas</strong> e, para ser habilitado, '
    f'<strong {B}>você precisa alcançar 60% de acertos</strong> (se for ampla concorrência) <strong {B}>ou 50% de acertos</strong> '
    f'(para candidatos autodeclarados pretos, pardos, indígenas, quilombolas ou com deficiência).',
    f'Isso significa que você não precisa pontuar mais que os seus concorrentes pra passar: <strong {B}>só depende de você.</strong>',
    'A habilitação vale por 2 anos, prorrogáveis por mais 2. E como esta é a 1ª edição, não existe prova anterior para medir a '
    'dificuldade. O caminho seguro é chegar preparado para uma prova difícil.',
]
for p, t in zip(ps, novos):
    p.clear(); p.append(frag(t))

total = sum(v for _, v in CARREIRAS); mx = max(v for _, v in CARREIRAS)
barras = ''.join(
    f'<div class="enap-bar"><div class="enap-bar-top"><span>{n}</span><b>{v} vagas</b></div>'
    f'<div class="enap-bar-track"><div class="enap-bar-fill" style="--w:{v / mx * 100:.0f}%"></div></div></div>'
    for n, v in CARREIRAS)
chart.clear()
chart.append(frag(
    f'<p class="text-sm text-text-secondary text-center font-medium mb-8">Vagas autorizadas por carreira</p>'
    f'<div class="enap-bars">{barras}</div>'
    f'<div class="enap-total"><span>Total</span><b>{total} vagas</b></div>'
    f'<p class="text-[10px] text-text-secondary text-center mt-4 italic">* Vagas autorizadas pela AGU para o concurso unificado das quatro carreiras. '
    f'Para se inscrever nesse concurso, você precisa ser habilitado no ENAP.</p>'))

# bloco "Estudar para o ENAM é diferente..."
txt = s_prova.find(cl('mt-24'))
h2 = txt.find('h2'); gcls = ' '.join(h2.find('span')['class'])
h2.clear(); h2.append(frag(f'Estudar para o<span class="{gcls}"> ENAP </span>é diferente de estudar para a OAB; para as provas da faculdade; e até mesmo para outros Concursos.'))
p1, p2, p3 = txt.find_all('p')
p1.clear(); p1.append(frag('<span class="font-semibold">O Cebraspe, banca escolhida para o ENAP, é conhecido por ter um padrão que se repete em todos os seus Concursos...</span><br/>E esse é o maior segredo para a sua aprovação!'))
p2.string = 'O VDE ENAP foi construído por um time de professores que entende o pensamento do Cebraspe.'
st = p3.find('strong'); st.string = ('E, por isso, todo o VDE ENAP, desde os materiais, aulas e recursos até a Plataforma VDE, '
                                     'foi construído para te tornar imbatível, confiante e preparado para a sua aprovação.')
# caixa verde: troca o emoji por ícone
for sp in s_prova.find_all('span'):
    if sp.string and '🎯' in sp.string:
        sp.clear(); sp.append(frag(icon('target', 'enap-target', 24)))
for a in s_prova.find_all('a', href='#purchase-section'):
    a.string = 'Quero entrar no VDE ENAP'

# ---------------- PROCRASTINAÇÃO ----------------
h2 = s_procr.find('h2'); sp = h2.find('span'); sp.string = 'VDE ENAP '
s_procr.find('p').string = 'Você pode ser habilitado na 1ª edição do ENAP.'
h2b = s_procr.find_all('h2')[1]
spans = h2b.find_all('span'); gcls = ' '.join(spans[0]['class'])
h2b.clear(); h2b.append(frag(
    f'Te entregamos um<span class="{gcls}"> Cronograma 100% planejado </span>por nós com<span class="{gcls}"> tudo o que você precisa estudar</span>, '
    f'todos os dias até a prova, para<span class="{gcls}"> alcançar as questões da sua aprovação</span>.'))
img = s_procr.find('img', src=re.compile('print-enam')); img['src'] = '/img/print-enap.webp'; img['alt'] = 'Cronograma do VDE ENAP na Plataforma VDE'
pp = s_procr.find(cl('text-center', 'mt-9')).find('p')
csp = ' '.join(pp.find('span')['class'])
pp.clear(); pp.append(frag(f'Não precisa mais se preocupar com o planejamento:<span class="{csp}"> é só sentar e estudar</span>.'))

# ---------------- METODOLOGIA ----------------
h2 = s_metodo.find('h2'); gcls = ' '.join(h2.find('span')['class'])
h2.clear(); h2.append(frag(f'A nossa metodologia te faz<span class="{gcls}"> aprender de verdade os conteúdos </span>e acaba com aquela sensação de esquecer tudo o que estuda.'))
p = s_metodo.find('p'); s1, s2 = p.find_all('strong')
p.clear(); p.append(s1); p.append(', e por isso esquece rápido, se perde no meio de tanta informação e não consegue evoluir. '
                                   'Nosso método transforma esse caos em clareza, '); p.append(s2); p.append('.')
for t in s_metodo.find_all('p'):
    if t.string and 'aprofundar o seu aprendizado' in t.string:
        t.string = t.string.replace(' – principalmente', ', principalmente')
for v in s_metodo.find_all('video'):
    v['src'] = SITE + v['src']; v['data-autoplay'] = '1'
for a in s_metodo.find_all('a', href='#purchase-section'):
    a.string = 'Quero entrar no VDE ENAP!'

# ---------------- vic.IA ----------------
p = s_vic.find('p'); st = p.find('strong'); br = p.find('br')
for n in list(p.contents):
    if n not in (st, br): n.extract()
p.append('Essa é nossa Inteligência Artificial, treinada com todos os nossos materiais e aulas e preparada para te ajudar nos seus estudos.')

# ---------------- MATERIAIS ----------------
h2 = s_mat.find('h2')
for n in h2.contents:
    if isinstance(n, str) and 'ENAM' in n: n.replace_with(n.replace('ENAM', 'ENAP'))
p = s_mat.find('p')
for n in p.contents:
    if isinstance(n, str) and '—' in n: n.replace_with(n.replace(' — sem perder tempo, sem correr riscos.', ', sem perder tempo e sem correr riscos.'))

# ---------------- PREÇO ----------------
h2 = s_preco.find('h2'); h2.find('span').string = 'ENAP'
desk = s_preco.find(cl('hidden', 'lg:flex'))
mob = s_preco.find(cl('flex', 'lg:hidden', 'mt-10'))
tpl_desk = str(desk.find('div', recursive=False))
tpl_mob = str(mob.find('div', recursive=False))

def card(tpl, o):
    c = frag(tpl)
    root = c.find('div')
    fita = root.find('div', recursive=False)  # fita "R$600 OFF"
    if o['fita']:
        fita.find('span').string = o['fita']
    else:
        fita.decompose()
    h3 = root.find('h3'); a, b = h3.find_all('span')
    a.string = o['titulo'][0]; b.string = ' ' + o['titulo'][1]
    sel = root.find('span', string=re.compile('ENAM')); sel.string = o['selo']
    pr = root.find(cl('flex-col', 'items-center', 'gap-1', 'mb-6'))
    de, por, av = pr.find_all('p')
    de.decompose()
    por.clear(); por.append(frag(f'Por {o["parcelas"]}x <strong class="font-semibold text-[1.75rem] leading-9">R${o["parcela"]}</strong>'))
    av.string = f'ou R${o["avista"]} à vista'
    btn = root.find('button', attrs={'data-slot': 'dialog-trigger'})
    for k in list(btn.attrs):
        if k.startswith('aria-') or k.startswith('data-'): del btn[k]
    btn['data-comprar'] = o['id']
    ul = root.find('ul'); ul.clear()
    for it in o['itens']:
        ul.append(frag(f'<li class="flex items-start gap-2 text-xs leading-[1.5] text-text-secondary"><span class="shrink-0">•</span><span>{it}</span></li>'))
    ul['data-lista'] = ''
    mais = root.find('button', class_=lambda c: c and 'lg:hidden' in c)
    if mais: mais['data-mais'] = ''
    saiba = root.find('div', attrs={'data-slot': 'dialog-trigger'})
    for k in list(saiba.attrs):
        if k.startswith('aria-') or k.startswith('data-') or k == 'type': del saiba[k]
    saiba['data-saiba'] = ''; saiba['role'] = 'button'; saiba['tabindex'] = '0'
    return str(c)

desk.clear(); desk.append(frag(''.join(card(tpl_desk, o) for o in OFERTAS)))
mob['class'] = ['flex', 'lg:hidden', 'enap-mob-cards']
mob.clear(); mob.append(frag(''.join(card(tpl_mob, o) for o in OFERTAS)))

# ---------------- COMPARAÇÃO ----------------
for p in s_compara.find_all('p'):
    if p.string and 'ENAM' in p.string: p.string = p.string.replace('ENAM', 'ENAP')
lg = s_compara.find('img', src=re.compile('logoenam')); lg['src'] = '/img/logo-enap.svg'; lg['alt'] = 'VDE ENAP'

# ---------------- PROFESSORES ----------------
for gdiv in s_prof.find_all('div', attrs={'role': 'group'}):
    nome = gdiv.find('p').get_text(strip=True)
    if nome in PROFESSORES_FORA: gdiv.decompose()
trilho = s_prof.find(cl('-ml-4')); trilho['data-trilho'] = ''
trilho.parent['class'] = ['enap-trilho-wrap']

# ---------------- FAQ ----------------
acc = s_faq.find(cl('w-full', exato=True))
itens = acc.find_all('div', class_=lambda c: c and 'border-t' in c, recursive=False)
tpl = str(itens[0])
VDE = g('VDE ENAP'); ENAP = g('ENAP')
FAQ = [
    ('O que é o ENAP?', [
        f'O {ENAP} é o Exame Nacional da Advocacia Pública, criado pela AGU na Portaria Normativa nº 243/2026.',
        'É uma prova objetiva e eliminatória que habilita você a se inscrever nos concursos de <strong class="text-text-primary">Advogado da União, '
        'Procurador da Fazenda Nacional, Procurador Federal e Procurador do Banco Central</strong>.']),
    ('O ENAP já é o concurso da AGU?', [
        f'Não. O {ENAP} é a etapa de habilitação.',
        'Quem for habilitado pode se inscrever nos concursos das quatro carreiras, que têm as suas próprias etapas. '
        'Sem a habilitação no ENAP, você não consegue nem fazer a inscrição.']),
    ('Quantos acertos eu preciso para ser habilitado?', [
        'Na ampla concorrência, <strong class="text-text-primary">60% da prova</strong>. Para candidatos autodeclarados pretos, pardos, indígenas, '
        'quilombolas ou com deficiência, <strong class="text-text-primary">50%</strong>.',
        'Numa prova de 60 questões, isso dá 36 e 30 acertos. Você não disputa vaga com ninguém no exame: só depende de você.']),
    ('Quando vai ser a prova?', [
        f'O Cebraspe foi escolhido como banca, mas o edital do 1º {ENAP} ainda não foi publicado.',
        'A data, a taxa e os locais da prova saem no edital. Assim que ele for publicado, o cronograma do curso acompanha o calendário oficial.']),
    ('Quando começa o cronograma do VDE ENAP?', [
        f'O cronograma do {VDE} começa em <strong class="text-text-primary">28/12/2026</strong>.',
        'A partir desse dia, a Plataforma VDE mostra exatamente o que estudar em cada dia até a prova.']),
    ('Quanto tempo vale a habilitação?', [
        '<strong class="text-text-primary">Dois anos</strong> a partir do resultado definitivo, prorrogáveis por mais dois.',
        'Ou seja: passando na 1ª edição, você pode prestar os concursos das quatro carreiras que abrirem nesse período.']),
    ('Qual a diferença entre a Turma 90 Dias e o Acesso Anual?', [
        f'A {g("Turma 90 Dias")} é a preparação para o 1º ENAP, com cronograma de 90 dias a partir de 28/12/2026.',
        f'O {g("Acesso Anual")} inclui essa mesma Turma 90 Dias para o 1º ENAP e ainda garante a preparação para o 2º ENAP, com a <strong class="text-text-primary">Turma Extensiva</strong> e a <strong class="text-text-primary">Turma Intensiva</strong>.',
        'Se você quer focar só na 1ª edição, a Turma 90 Dias resolve. Se quer deixar as duas primeiras edições garantidas, o Acesso Anual é o caminho.']),
    ('Eu preciso estudar quantas horas por dia para passar no ENAP?', [
        'Para acompanhar o cronograma completo, recomendamos em média <strong class="text-text-primary">4 horas de estudo por dia</strong>.',
        'Esse tempo inclui leitura da teoria sistematizada, estudo da legislação e da jurisprudência e resolução de questões, que é o que realmente consolida o aprendizado.',
        'Quanto mais consistente for sua rotina, maiores serão suas chances de chegar competitivo no dia da prova.']),
    ('Posso fazer o VDE ENAP mesmo que esteja começando a estudar agora (do zero)?', [
        f'Pode. O {VDE} foi pensado para quem vai fazer a 1ª edição da prova, e o cronograma indica exatamente o que estudar a cada dia.',
        'Quem já tem alguma base aproveita mais rápido, mas quem começa do zero também consegue seguir o passo a passo desde o primeiro dia.']),
    ('Qual a ementa do curso?', [
        f'O {VDE} cobre as disciplinas previstas para a prova, com foco no padrão de cobrança do Cebraspe.',
        '<span class="mb-4 block">A preparação inclui:</span><ul class="list-disc pl-5 space-y-1 italic">' + ''.join(f'<li>{d}</li>' for d in DISCIPLINAS) + '</ul>',
        'O cronograma prioriza os assuntos com maior chance de cobrança, para direcionar seu tempo ao que aumenta suas chances de habilitação.']),
    ('Como funciona a Garantia VDE?', [
        'A <strong class="text-text-primary">Garantia VDE</strong> é o nosso compromisso com a sua satisfação!',
        'Você tem <strong class="text-text-primary">7 dias corridos</strong>, a partir da data da compra, para testar a plataforma, assistir às aulas e conhecer o método.',
        'Se dentro desse prazo você entender que o curso não é para você, pode solicitar o <strong class="text-text-primary">reembolso total, sem burocracia</strong>.',
        'Queremos que você se sinta 100% seguro com a sua escolha, e veja com os próprios olhos a qualidade do que entregamos.']),
]
novos = []
for i, (q, resp) in enumerate(FAQ):
    it = frag(tpl)
    bt = it.find('button')
    sv = bt.find('svg').extract(); bt.clear(); bt.append(q); bt.append(sv)
    bt['id'] = f'faq-q{i}'
    reg = it.find('div', attrs={'role': 'region'}); reg['id'] = f'faq-a{i}'; reg['aria-labelledby'] = f'faq-q{i}'
    box = it.find('div', class_=lambda c: c and 'space-y-2.5' in c); box.clear()
    for r in resp:
        box.append(frag(r) if r.startswith('<span class="mb-4') else frag(f'<p>{r}</p>'))
    novos.append(str(it))
for it in itens: it.decompose()
acc.append(frag(''.join(novos)))

# ---------------- BLOG: não há posts do ENAP ----------------
s_blog.decompose()

# ---------------- LINKS RELATIVOS -> site oficial ----------------
for t in soup.find_all(href=True):
    h = t['href']
    if h.startswith('/') and not h.startswith(('/_next', '/img', '/enap.css', '/favicon')):
        t['href'] = SITE + h
for t in soup.find_all(src=True):
    if t['src'].startswith('/videos'): t['src'] = SITE + t['src']

# ---------------- MODAIS + JS ----------------
modais = open(f'{ROOT}/src/modais.html', encoding='utf-8').read()
cfg = {'ofertas': {o['id']: {'checkout': o['checkout'], 'nome': ' '.join(o['titulo'])} for o in OFERTAS},
       'lead': LEAD_ENDPOINT}
modais = modais.replace('{{ICON_X}}', icon('x', 'w-4 h-4 md:w-5 md:h-5 text-text-primary', 24)) \
               .replace('{{ICON_CHECK}}', icon('check', 'enap-check-ico', 14)) \
               .replace('{{ICON_ARROW}}', icon('arrow-right', '', 18))
for nm in ['monitor', 'calendar-days', 'notebook-text', 'book-marked', 'square-play', 'chart-column', 'timer']:
    modais = modais.replace('{{I:%s}}' % nm, icon(nm, '', 30))
soup.body.append(frag(modais))
soup.body.append(frag(f'<script>window.ENAP={json.dumps(cfg, ensure_ascii=False)};</script><script src="/enap.js" defer></script>'))

out = str(soup)
# trava: nada de ENAM/FGV sobrando no texto visível
vis = BeautifulSoup(out, 'html.parser')
for t in vis(['script', 'style']): t.decompose()
texto = vis.get_text(' ')
for proibido in ['ENAM', 'Enam', 'FGV', '—', '🎯', '👉', 'Enfam']:
    ocorr = [m.start() for m in re.finditer(re.escape(proibido), texto)]
    for o in ocorr: print(f'AVISO: "{proibido}" ainda aparece: ...{texto[max(0, o - 60):o + 60]!r}')
open(f'{ROOT}/site/index.html', 'w', encoding='utf-8').write(out)
print('ok', len(out))
