/* Tienda PanaRepara — catálogo con búsqueda, filtros y paginación
   (escritorio: 8 por página = 4x2 · móvil: 6 por página = 2x3) */
(function () {
  const GRID   = document.getElementById('tiendaGrid');
  if (!GRID) return;
  const BUSCAR = document.getElementById('tiendaBuscar');
  const CATS   = document.getElementById('tiendaCats');
  const PAG    = document.getElementById('tiendaPag');
  const VACIO  = document.getElementById('tiendaVacio');
  const SEC    = document.getElementById('tienda');
  const WA     = '50760322222';
  // Español de referencia. servicios.js de cada idioma (en/, zh/, ja/) define PR_IDIOMA con sus textos.
  const I18N = window.PR_I18N;
  const RAIZ = I18N.raiz;
  const FICHAS = I18N.esEspanol ? 'producto/' : 'product/'; // cada idioma tiene su carpeta de fichas
  const T = I18N.completar({
    cats: { Todas: 'Todas', Tintas: 'Tintas', Toners: 'Tóner', Laptop: 'Laptop', TV: 'TV' },
    error: 'No se pudo cargar el catálogo. Escríbenos por WhatsApp.',
    anterior: 'Página anterior', siguiente: 'Página siguiente', pagina: 'Página ',
    info: (p, tp, n) => 'Página ' + p + ' de ' + tp + ' · ' + n + (n === 1 ? ' producto' : ' productos'),
    comprar: 'Comprar por WhatsApp', moneda: 'B/. ',
    msg: (p, precio) => 'Hola PanaRepara, me interesa comprar:\n' + p.nombre + '\n' +
      'Código: ' + (p.codigo || '') + '\nPrecio: B/.' + precio + '\n¿Está disponible?'
  }, (window.PR_IDIOMA || {}).tienda, 'tienda');
  const catTxt = c => T.cats[c] || c;
  const mqMovil = window.matchMedia('(max-width: 768px)');

  let todos = [], filtrados = [], pagina = 1, cat = 'Todas', q = '';

  const esc = s => String(s).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  // minúsculas + sin tildes, para buscar sin importar acentos
  const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const porPagina = () => mqMovil.matches ? 6 : 8;
  const totalPaginas = () => Math.max(1, Math.ceil(filtrados.length / porPagina()));

  const leer = url => fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); });
  // Nombres traducidos del catálogo: { código: nombre }. Si falta uno, se muestra el original y queda anotado.
  const nombres = I18N.esEspanol ? Promise.resolve({})
    : leer('productos.json?v=1').catch(() => { I18N.pendiente('productos.json'); return {}; });

  Promise.all([leer(RAIZ + 'productos.json?v=2'), nombres])
    .then(([data, trad]) => {
      data.forEach(p => {
        p.original = p.nombre;
        if (I18N.esEspanol) return;
        if (trad[p.codigo]) p.nombre = trad[p.codigo];
        else { p.sinTraducir = true; I18N.pendiente('producto ' + p.codigo); }
      }); todos = data; construirCats(); aplicar(); })
    .catch(() => { GRID.innerHTML = '<p class="tienda-vacio">' + T.error + '</p>'; });

  function construirCats() {
    const cats = ['Todas', ...Array.from(new Set(todos.map(p => p.cat))).sort()];
    CATS.innerHTML = cats.map(c =>
      `<button type="button" class="tienda-chip${c === 'Todas' ? ' activo' : ''}" aria-pressed="${c === 'Todas'}" data-cat="${esc(c)}">${esc(catTxt(c))}</button>`
    ).join('');
    CATS.addEventListener('click', e => {
      const b = e.target.closest('.tienda-chip');
      if (!b) return;
      cat = b.dataset.cat;
      CATS.querySelectorAll('.tienda-chip').forEach(x => {
        x.classList.toggle('activo', x === b);
        x.setAttribute('aria-pressed', x === b);
      });
      aplicar();
    });
  }

  function aplicar() {
    if (!todos.length) return; // el catálogo aún no cargó
    // divide la búsqueda en palabras: deben estar TODAS (en cualquier orden)
    const toks = norm(q).split(/\s+/).filter(Boolean);
    filtrados = todos.filter(p => {
      const okCat = cat === 'Todas' || p.cat === cat;
      if (!okCat) return false;
      if (!toks.length) return true;
      const hay = norm(p.nombre + ' ' + p.original + ' ' + (p.codigo || '') + ' ' + p.cat + ' ' + catTxt(p.cat));
      return toks.every(t => hay.includes(t));
    });
    pagina = 1;
    VACIO.hidden = filtrados.length > 0;
    render();
  }

  function render() {
    const pp = porPagina();
    const tp = totalPaginas();
    if (pagina > tp) pagina = tp;
    const ini = (pagina - 1) * pp;
    const items = filtrados.slice(ini, ini + pp);
    const frag = document.createDocumentFragment();
    items.forEach(p => frag.appendChild(tarjeta(p)));
    GRID.innerHTML = '';
    GRID.appendChild(frag);
    renderPaginacion(tp);
  }

  function irA(p, scroll) {
    pagina = p;
    render();
    if (scroll !== false && SEC) SEC.scrollIntoView({ block: 'start' });
  }

  function renderPaginacion(tp) {
    PAG.innerHTML = '';
    if (tp <= 1) return;

    const btn = (txt, destino, extra, label) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'pag-btn' + (extra ? ' ' + extra : '');
      b.textContent = txt;
      if (label) b.setAttribute('aria-label', label);
      if (destino) b.addEventListener('click', () => irA(destino));
      else b.disabled = true;
      return b;
    };

    PAG.appendChild(btn('‹', pagina > 1 ? pagina - 1 : null, 'pag-nav', T.anterior));

    const nums = [...new Set([1, pagina - 1, pagina, pagina + 1, tp])].filter(n => n >= 1 && n <= tp).sort((a, b) => a - b);
    let last = 0;
    nums.forEach(n => {
      if (n - last > 1) {
        const d = document.createElement('span');
        d.className = 'pag-dots';
        d.textContent = '…';
        PAG.appendChild(d);
      }
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'pag-num' + (n === pagina ? ' activo' : '');
      b.textContent = n;
      b.setAttribute('aria-label', T.pagina + n);
      if (n === pagina) b.setAttribute('aria-current', 'page');
      b.addEventListener('click', () => irA(n));
      PAG.appendChild(b);
      last = n;
    });

    PAG.appendChild(btn('›', pagina < tp ? pagina + 1 : null, 'pag-nav', T.siguiente));

    const info = document.createElement('span');
    info.className = 'pag-info';
    info.textContent = T.info(pagina, tp, filtrados.length);
    PAG.appendChild(info);
  }

  function tarjeta(p) {
    const precio = Number(p.precio).toFixed(2);
    const msg = encodeURIComponent(T.msg(p, precio));
    const page = p.img.replace('images/tienda/', FICHAS).replace(/\.jpg$/i, '.html');
    const el = document.createElement('article');
    el.className = 'tienda-card';
    el.innerHTML =
      '<a class="tienda-img" href="' + page + '" tabindex="-1" aria-hidden="true"><img src="' + RAIZ + p.img + '" alt="" loading="lazy" decoding="async"></a>' +
      '<div class="tienda-info">' +
        '<span class="tienda-cat">' + esc(catTxt(p.cat)) + '</span>' +
        '<h3 class="tienda-nombre"' + (p.sinTraducir ? ' lang="es"' : '') + '><a href="' + page + '">' + esc(p.nombre) + '</a></h3>' +
        '<div class="tienda-precio">' + T.moneda + precio + '</div>' +
        '<a class="tienda-comprar" href="https://wa.me/' + WA + '?text=' + msg + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(T.comprar + ': ' + p.nombre) + '">' + T.comprar + '</a>' +
      '</div>';
    return el;
  }

  let t;
  BUSCAR.addEventListener('input', () => {
    clearTimeout(t);
    t = setTimeout(() => { q = BUSCAR.value; aplicar(); }, 180);
  });

  // Recalcular por página al cambiar entre móvil/escritorio
  const onBP = () => { if (filtrados.length) render(); };
  if (mqMovil.addEventListener) mqMovil.addEventListener('change', onBP);
  else if (mqMovil.addListener) mqMovil.addListener(onBP);

})();
