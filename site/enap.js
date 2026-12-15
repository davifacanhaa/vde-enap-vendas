/* Interações da página VDE ENAP (substitui o React do site oficial) */
(function () {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const CFG = window.ENAP || { ofertas: {}, lead: '' };
  const main = $('main');
  const secs = [...main.children];

  /* ---------- tour da plataforma (desktop) ---------- */
  const hero = secs[0];
  const tourImgs = $$('.aspect-\\[16\\/7\\] > img', hero);
  const tourBtns = $$('button', hero);
  if (tourImgs.length && tourBtns.length) {
    const radioOff = tourBtns[1].querySelector('svg.absolute').outerHTML;
    const radioOn = radioOff
      .replace(/fill="#E6E6E6"/, 'fill="url(#enapRadio)"')
      .replace('</svg>', '<defs><linearGradient id="enapRadio" x1="0.668" x2="17.335" y1="9" y2="9" gradientUnits="userSpaceOnUse"><stop stop-color="var(--color-from)"></stop><stop offset="1" stop-color="var(--color-to)"></stop></linearGradient></defs></svg>')
      .replace(/d="M9\.001 17\.333/, 'd="M9.001 13.167q1.73 0 2.948-1.22Q13.17 10.73 13.168 9t-1.219-2.948q-1.218-1.22-2.948-1.219-1.728 0-2.948 1.219Q4.835 7.27 4.835 9t1.218 2.948 2.948 1.218m0 4.166');
    const OFF_BTN = 'bg-borderColor-primary', ON_BTN = ['bg-gradient-to-r', 'from-[var(--color-from)]', 'to-[var(--color-to)]'];
    const OFF_TXT = ['text-text-secondary', 'font-medium'], ON_TXT = ['bg-gradient-to-r', 'from-[var(--color-from)]', 'to-[var(--color-to)]', 'bg-clip-text', 'text-transparent', 'font-semibold'];
    let atual = -1;
    const mostra = (i) => {
      tourImgs.forEach((img, k) => {
        const on = k === i + 1;
        img.classList.toggle('opacity-100', on);
        img.classList.toggle('opacity-0', !on);
        img.classList.toggle('pointer-events-none', !on);
      });
      tourBtns.forEach((b, k) => {
        const on = k === i;
        b.classList.toggle(OFF_BTN, !on); ON_BTN.forEach((c) => b.classList.toggle(c, on));
        const sp = b.querySelector('span'); OFF_TXT.forEach((c) => sp.classList.toggle(c, !on)); ON_TXT.forEach((c) => sp.classList.toggle(c, on));
        const r = b.querySelector('svg.absolute'); if (r) r.outerHTML = on ? radioOn : radioOff;
      });
      atual = i;
    };
    tourBtns.forEach((b, i) => b.addEventListener('click', () => mostra(i)));
  }

  /* ---------- vídeos da metodologia: tocam quando aparecem ---------- */
  const reduz = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const io = new IntersectionObserver((ents) => ents.forEach((e) => {
    const v = e.target;
    if (e.isIntersecting && !reduz) v.play().catch(() => {}); else v.pause();
  }), { threshold: 0.35 });
  $$('video[data-autoplay]').forEach((v) => { v.muted = true; io.observe(v); });

  /* ---------- barras de vagas ---------- */
  const bars = $('.enap-bars');
  if (bars) new IntersectionObserver((ents, o) => ents.forEach((e) => { if (e.isIntersecting) { bars.classList.add('is-on'); o.disconnect(); } }), { threshold: 0.4 }).observe(bars);

  /* ---------- FAQ (um aberto por vez) ---------- */
  const faqItens = $$('[data-slot="accordion-item"]');
  const setFaq = (it, open) => {
    const st = open ? 'open' : 'closed';
    it.dataset.state = st;
    $$('[data-state]', it).forEach((n) => (n.dataset.state = st));
    const bt = $('button', it); if (bt) bt.setAttribute('aria-expanded', open);
  };
  faqItens.forEach((it) => {
    const bt = $('button', it);
    bt.addEventListener('click', () => {
      const abrir = it.dataset.state !== 'open';
      faqItens.forEach((o) => setFaq(o, false));
      setFaq(it, abrir);
    });
  });

  /* ---------- cards de preço: "Mais informações" no celular ---------- */
  $$('[data-mais]').forEach((b) => b.addEventListener('click', () => {
    const card = b.closest('.rounded-3xl');
    const ul = $('[data-lista]', card);
    const ab = !ul.classList.contains('is-aberta');
    ul.classList.toggle('is-aberta', ab); b.classList.toggle('is-aberto', ab);
    b.querySelector('span').textContent = ab ? 'Menos informações' : 'Mais informações';
  }));

  /* ---------- modais ---------- */
  const ov = $('[data-overlay]');
  let aberto = null, voltarFoco = null;
  const abre = (m) => {
    voltarFoco = document.activeElement;
    aberto = m; ov.hidden = false; m.hidden = false; document.body.classList.add('enap-travado');
    const f = m.querySelector('input, a, button'); if (f) setTimeout(() => f.focus(), 30);
  };
  const fecha = () => {
    if (!aberto) return;
    aberto.hidden = true; ov.hidden = true; document.body.classList.remove('enap-travado'); aberto = null;
    if (voltarFoco) voltarFoco.focus({ preventScroll: true });
  };
  ov.addEventListener('click', fecha);
  $$('[data-fechar]').forEach((b) => b.addEventListener('click', fecha));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { fecha(); fechaMenu(); } });

  const mSaiba = $('#modal-saiba');
  $$('[data-saiba]').forEach((b) => {
    b.addEventListener('click', () => abre(mSaiba));
    b.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); abre(mSaiba); } });
  });

  /* ---------- formulário de compra -> checkout Hotmart ---------- */
  const mComprar = $('#modal-comprar');
  const form = $('#form-comprar');
  const [iNome, iEmail, iTel] = ['#name', '#email', '#phone'].map((s) => $(s, form));
  const aceite = $('#aceite-termos');
  const enviar = $('button[type=submit]', form);
  const sel = $('[data-selecionado]', mComprar);
  let oferta = null;

  const soDig = (s) => s.replace(/\D/g, '');
  const mascara = (v) => {
    const d = soDig(v).slice(0, 11);
    if (d.length <= 2) return d.length ? '(' + d : '';
    if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
    if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
    return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
  };
  const emailOk = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim());
  const valido = () => iNome.value.trim().split(/\s+/).length >= 2 && emailOk(iEmail.value) && soDig(iTel.value).length >= 10 && aceite.getAttribute('aria-checked') === 'true';
  const atualiza = () => { enviar.disabled = !valido(); };
  iTel.addEventListener('input', () => { iTel.value = mascara(iTel.value); atualiza(); });
  [iNome, iEmail].forEach((i) => i.addEventListener('input', atualiza));
  aceite.addEventListener('click', () => { aceite.setAttribute('aria-checked', aceite.getAttribute('aria-checked') === 'true' ? 'false' : 'true'); atualiza(); });

  $$('[data-comprar]').forEach((b) => b.addEventListener('click', () => {
    oferta = b.dataset.comprar;
    const o = CFG.ofertas[oferta];
    sel.innerHTML = o ? `Curso selecionado: <strong>VDE ENAP ${o.nome}</strong>` : '';
    abre(mComprar);
  }));

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!valido() || !oferta) return;
    const o = CFG.ofertas[oferta];
    const url = new URL(o.checkout);
    // repassa UTMs e parâmetros de rastreio da página (utm_*, src, sck, xcod...)
    new URLSearchParams(location.search).forEach((v, k) => { if (!url.searchParams.has(k)) url.searchParams.set(k, v); });
    url.searchParams.set('name', iNome.value.trim());
    url.searchParams.set('email', iEmail.value.trim());
    url.searchParams.set('phonenumber', soDig(iTel.value));
    if (CFG.lead) {
      try {
        fetch(CFG.lead, { method: 'POST', keepalive: true, headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ nome: iNome.value.trim(), email: iEmail.value.trim(), telefone: soDig(iTel.value), produto: o.nome, origem: 'vendas-enap', pagina: location.href, data: new Date().toISOString() }) });
      } catch (_) {}
    }
    if (window.__enapDryRun) { window.__enapUltimaUrl = url.toString(); return; } // usado só para testar
    enviar.disabled = true;
    location.href = url.toString();
  });

  /* ---------- professores: rolagem automática lenta ---------- */
  const trilho = $('.enap-trilho-wrap');
  if (trilho) {
    let pausa = false;
    ['mouseenter', 'touchstart', 'focusin'].forEach((ev) => trilho.addEventListener(ev, () => (pausa = true), { passive: true }));
    trilho.addEventListener('mouseleave', () => (pausa = false));
    setInterval(() => {
      if (pausa || reduz || document.hidden) return;
      const card = trilho.querySelector('[role=group]'); if (!card) return;
      const fim = trilho.scrollLeft + trilho.clientWidth >= trilho.scrollWidth - 4;
      trilho.scrollTo({ left: fim ? 0 : trilho.scrollLeft + card.offsetWidth, behavior: 'smooth' });
    }, 3500);
  }

  /* ---------- header: dropdowns e menu mobile ---------- */
  const S = 'https://metodovde.com.br';
  const MENUS = {
    'OAB': [['1ª Fase OAB', S + '/primeirafase'], ['2ª Fase OAB', S + '/segundafase']],
    'Concursos': [['Carreiras Jurídicas', S + '/concursos/carreirasjuridicas'], ['ENAM', S + '/concursos/enam'], ['Tribunais', S + '/concursos/tribunais']],
    'Gabaritaço': [['Gabaritaço 1ª Fase', S + '/primeirafase/gabaritaco'], ['Gabaritaço 2ª Fase', S + '/segundafase/gabaritaco'], ['Gabaritaço Concursos', S + '/concursos/gabaritaco']],
    'Livros': [['Kit de Livros', 'https://www.editorajuspodivm.com.br/como-se-preparar-para-o-exame-de-ordem-oab-2025'], ['Vadão', 'https://www.editorajuspodivm.com.br/catalogsearch/result/?q=vadao']],
    'Suporte': [['Falar com time de especialistas', 'https://vdelinks.com.br/4XKBfG'], ['Suporte técnico', 'https://api.whatsapp.com/send?phone=5585992464391&text=Ol%C3%A1.%20Vim%20do%20site%20do%20M%C3%A9todo%20VDE%20e%20preciso%20de%20ajuda!'], ['suporte@metodovde.com.br', 'mailto:suporte@metodovde.com.br']],
    'Login': [['Plataforma VDE Concursos', 'https://concursos.metodovde.com.br']],
  };
  const menu = $('#enap-menu');
  let dono = null;
  const fechaMenu = () => { menu.hidden = true; menu.classList.remove('is-mobile'); dono = null; };
  const link = ([t, h]) => `<a href="${h}"${h.startsWith('http') ? ' target="_blank" rel="noopener"' : ''}>${t}</a>`;
  const abreMenu = (btn, html, mobile) => {
    if (dono === btn) return fechaMenu();
    menu.innerHTML = html; menu.hidden = false; dono = btn;
    menu.classList.toggle('is-mobile', !!mobile);
    const r = btn.getBoundingClientRect();
    menu.style.top = r.bottom + 8 + 'px';
    if (!mobile) {
      const w = menu.offsetWidth;
      menu.style.left = Math.min(Math.max(12, r.left), innerWidth - w - 12) + 'px';
    }
  };
  const header = $('header');
  $$('button', header).forEach((b) => {
    const t = b.textContent.trim();
    const chave = Object.keys(MENUS).find((k) => t.startsWith(k));
    if (chave) b.addEventListener('click', (e) => { e.stopPropagation(); abreMenu(b, MENUS[chave].map(link).join('')); });
    else if (/Abrir Menu/.test(t)) b.addEventListener('click', (e) => {
      e.stopPropagation();
      const html = Object.entries(MENUS).map(([k, v]) => `<div class="enap-menu-tit">${k}</div>${v.map(link).join('')}`).join('') + `<div class="enap-menu-tit">Blog</div>${link(['Blog do Método VDE', S + '/blog'])}`;
      abreMenu(b, html, true);
    });
  });
  document.addEventListener('click', (e) => { if (!menu.hidden && !menu.contains(e.target)) fechaMenu(); });
  addEventListener('scroll', () => { if (!menu.hidden && !menu.classList.contains('is-mobile')) fechaMenu(); }, { passive: true });
})();
