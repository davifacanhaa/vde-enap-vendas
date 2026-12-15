# VDE ENAP · página de vendas

Clone da página https://metodovde.com.br/concursos/enam (mesmo HTML, CSS compilado, fontes e imagens do site oficial), com a copy adaptada para o 1º ENAP.

## Como editar
- Copy, ofertas, checkouts, carreiras, disciplinas e FAQ: constantes no topo de `build.py` e nos blocos de cada seção.
- Depois de editar: `python3 build.py` (gera `site/index.html`).
- Modais (compra e "Saiba mais"): `src/modais.html`. Interações: `site/enap.js`. Estilos novos: `site/enap.css`.
- Base intocada do ENAM: `ref/stripped.html` (HTML sem scripts) e `ref/enam.html` (original).
- Preview: config `enap-vendas` (porta 4320) no launch.json do viciosends.
- Deploy (quando aprovado): `export npm_config_cache=/tmp/npmcache-funil && npx -y vercel --prod --yes` (serve a pasta `site/`).

## Assets gerados
- `site/img/print-enap.webp`: print do cronograma do ENAM com Penal/Empresarial trocados por Direitos Humanos/Direito Digital e semana começando em 28/12 (`tools/print_cronograma.py`, constante INICIO).
- `site/img/logo-enap.svg` e `logo-enap-preta.svg`: logos PROVISÓRIAS, feitas trocando o M por P na logo do ENAM (`tools/logo_enap.py`). Trocar pela logo oficial quando chegar.

## Checkout
"Comprar agora" abre o mesmo modal do site (nome, e-mail, telefone, aceite dos termos) e redireciona pra Hotmart com `name`, `email`, `phonenumber` e as UTMs da URL da página.
- 90 Dias: https://pay.hotmart.com/L108958286Q?off=zqawk1ua (R$ 997)
- Anual: https://pay.hotmart.com/U108958319K?off=rmr3pvhz (R$ 1.997)
- `LEAD_ENDPOINT` no build.py (vazio): se preenchido, manda um POST com os dados antes do redirecionamento.

## Pendências (validar com o Davi)
- Produtos na Hotmart ainda em rascunho: o checkout só funciona depois de publicar.
- Parcela 12x calculada pela mesma taxa do ENAM (R$ 97,14 e R$ 194,57): conferir no checkout.
- Itens dos cards: "Acesso até a prova (1º ENAP)" no 90 Dias (a confirmar). Anual = Turma 90 Dias (1º ENAP) + Turma Extensiva e Turma Intensiva (2º ENAP), confirmado pelo Davi em 15/12. Fita "Mais completo" no Anual; sem preço "De/Por" (não há desconto definido).
- Amostra grátis aponta pro PDF de Atos Administrativos do ENAM (nome do arquivo diz ENAM).
- Professores: tirei os de Penal e Empresarial; não há professor de Direito Digital no time do ENAM.
- Seção do blog removida (não há posts do ENAP).
- `robots noindex` ligado; tirar quando for pro ar de verdade.
