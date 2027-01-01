/* Pruebas en un navegador real, como un cliente: node _herramientas/pruebas.js
   Necesita Playwright (npm i -g playwright). Levanta el sitio en local; no toca el sitio publicado.
   WhatsApp, llamadas y Google quedan bloqueados: no se envía nada.
   ANCHO=390 prueba un solo tamaño.
   Opcional: AXE=/ruta/axe.min.js agrega la revisión de accesibilidad; FOTOS=/carpeta guarda capturas. */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const TIPOS = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', gif: 'image/gif', mp4: 'video/mp4' };
const servidor = http.createServer((q, r) => {
  let f = path.join(raiz, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (f.endsWith(path.sep)) f += 'index.html';
  const hay = f.startsWith(raiz) && fs.existsSync(f) && fs.statSync(f).isFile();
  if (!hay) f = path.join(raiz, '404.html');
  r.writeHead(hay ? 200 : 404, { 'content-type': TIPOS[f.split('.').pop()] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(r);
});

const L = ['es', 'en', 'zh', 'ja'];
const NOMBRE = { es: 'Español', en: 'English', zh: '简体中文', ja: '日本語' };
const HTML = { es: 'es-PA', en: 'en', zh: 'zh-CN', ja: 'ja' };
const SERV = [['reparacion-de-laptops', 'laptop'], ['reparacion-de-macbook', 'macbook'], ['reparacion-de-televisores', 'tv'], ['reparacion-de-impresoras', 'printer'], ['reparacion-de-bocinas-bose', 'bose-speaker']];
const FICHAS = ['010343885295', 'MCP6852'];  // una normal y la de nombre más largo
const ruta = {
  inicio: l => (l === 'es' ? '/' : `/${l}/`),
  contacto: l => (l === 'es' ? '/contacto/' : `/${l}/contact/`)
};
SERV.forEach(([es, x]) => { ruta[x] = l => (l === 'es' ? `/${es}/` : `/${l}/${x}-repair/`); });
const TIENDA = { '': ['', ''], baterias: ['baterias-para-laptop/', 'laptop-batteries/'], tintas: ['tintas/', 'ink/'] };
Object.entries(TIENDA).forEach(([k, [a, b]]) => { ruta['tienda ' + k] = l => (l === 'es' ? `/tienda/${a}` : `/${l}/shop/${b}`); });
const GUIAS = ['cambio-de-pantalla-de-laptop', 'laptop-no-enciende', 'laptop-no-carga', 'mantenimiento-de-laptop'];  // solo en español
FICHAS.forEach(c => { ruta['ficha ' + c] = l => (l === 'es' ? `/producto/${c}.html` : `/${l}/product/${c}.html`); });

const FALLA = { es: 'No enciende: ¿cuánto cuesta? 100% ñ & #1', en: 'It won\'t turn on & beeps #2 (100%)', zh: '无法开机，充电灯闪烁。\n第二行 & 100%', ja: '電源が入りません。ランプが点滅します。\n２行目 & 100%' };
const SALUDO = { es: 'Hola, PanaRepara.', en: 'Hello PanaRepara.', zh: '您好 PanaRepara', ja: 'PanaRepara ご担当者様' };

// node pruebas.js [presentacion|cliente|selector|respaldo ...]; sin nada, todas
const partes = process.argv.slice(2), parte = n => !partes.length || partes.includes(n);
let bien = 0; const mal = [];
const ok = (c, m) => { if (c) bien++; else { mal.push(m); console.log('  FALLO', m); } };

(async () => {
  await new Promise(k => servidor.listen(0, '127.0.0.1', k));
  const B = 'http://127.0.0.1:' + servidor.address().port;
  const nav = await chromium.launch();
  const fuentes = {}; // la tipografía se descarga una sola vez
  const axe = process.env.AXE ? fs.readFileSync(process.env.AXE, 'utf8') : null;

  async function contexto(w, h, extra) {
    const c = await nav.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce', ...extra });
    await c.route(u => !u.href.startsWith(B), async r => {
      const u = r.request().url();
      if (!/^https:\/\/fonts\.(googleapis|gstatic)\.com/.test(u)) return r.abort();
      fuentes[u] ??= r.fetch().then(async x => ({ status: x.status(), headers: x.headers(), body: await x.body() })).catch(() => null);
      const x = await fuentes[u];
      return x ? r.fulfill(x) : r.abort();
    });
    await c.addInitScript(() => { window.__abierto = []; window.open = u => { window.__abierto.push(u); return null; }; });
    return c;
  }
  async function abrir(c, u, etiqueta) {
    const p = await c.newPage();
    p.on('pageerror', e => ok(false, `${etiqueta}: error de JavaScript: ${e.message}`));
    p.on('console', m => { if (/\[i18n\]/.test(m.text())) ok(false, `${etiqueta}: ${m.text()}`); });
    p.on('response', r => { if (r.url().startsWith(B) && r.status() >= 400) ok(false, `${etiqueta}: ${r.status()} ${r.url()}`); });
    await p.goto(B + u);
    return p;
  }

  /* 1. Presentación de cada página en cuatro tamaños */
  if (parte('presentacion')) for (const [w, h, n] of [[320, 640, 'celular pequeño'], [390, 844, 'celular'], [768, 1024, 'tablet'], [1366, 768, 'computadora']].filter(t => !process.env.ANCHO || process.env.ANCHO === String(t[0]))) {
    const c = await contexto(w, h);
    await Promise.all(L.map(async l => { for (const x of [...Object.keys(ruta), ...(l === 'es' ? GUIAS : [])]) {
      const e = `${n} ${l} ${x}`, p = await abrir(c, ruta[x] ? ruta[x](l) : `/${x}/`, e);
      if (x === 'inicio') await p.waitForSelector('.tienda-card');
      ok(await p.evaluate(() => document.documentElement.lang) === HTML[l], `${e}: idioma del documento`);
      if (x === 'inicio') { // con el formulario y las pestañas abiertos
        await p.locator('.equipo-card[data-equipo=laptops]').click();
        await p.evaluate(() => { document.querySelector('#btnWhatsapp').click(); document.querySelector('#verMasResenas').checked = true; });
      }
      await p.evaluate(() => document.querySelectorAll('main details').forEach(d => { d.removeAttribute('name'); d.open = true; }));
      const v = await p.evaluate(() => {
        const W = document.documentElement.clientWidth, r = [];
        if (document.documentElement.scrollWidth > W) r.push('desbordamiento horizontal ' + document.documentElement.scrollWidth);
        const visible = e => e.checkVisibility && e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true });
        const els = [...document.querySelectorAll('a,button,h1,h2,h3,h4,p,summary,label,input,select,textarea,.tbadge')].filter(e => visible(e) && !e.closest('.marcas,.saltar,.idioma-lista'));
        for (const e of els) {
          const b = e.getBoundingClientRect(), t = (e.innerText || e.id || '').trim().slice(0, 30);
          if (b.width && (b.right > W + 1 || b.left < -1)) r.push('fuera de pantalla: ' + t);
          if (t && e.matches('a,button,h1,h2,h3,p,label') && !e.matches('.idioma *') && !e.closest('.tienda-nombre') && getComputedStyle(e).display !== 'inline' && e.scrollWidth > e.clientWidth + 2) r.push('texto cortado: ' + t);
          if (t && parseFloat(getComputedStyle(e).fontSize) < 11) r.push('letra muy pequeña: ' + t);
        }
        // contraste sobre el fondo oscuro de la página (axe no evalúa los fondos degradados)
        const luz = c => { const v = c.map(n => (n /= 255) <= .03928 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
        const rgb = s => s.match(/[\d.]+/g).map(Number);
        for (const e of els.filter(e => e.matches('h1,h2,h3,p'))) {
          let q = e, propio = false;
          while (q && q !== document.body) { const s = getComputedStyle(q), f = rgb(s.backgroundColor); if (s.backgroundImage !== 'none' || f.length < 4 || f[3] > .5) propio = true; q = q.parentElement; }
          if (!propio && (luz(rgb(getComputedStyle(e).color)) + .05) / (luz([21, 87, 111]) + .05) < 4.5) r.push('poco contraste con el fondo: ' + e.innerText.slice(0, 30));
        }
        const nav = [...document.querySelectorAll('.nav > a, .nav-idioma, .logo-img, .marca')].map(e => [e, e.getBoundingClientRect()]).filter(x => x[1].width);
        nav.forEach(([a, x], i) => nav.slice(i + 1).forEach(([b, y]) => { if (x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) r.push('menú superpuesto: ' + a.textContent.trim() + ' / ' + b.textContent.trim()); }));
        const enc = document.querySelector('.header'), alto = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h'));
        if (enc && enc.offsetHeight > alto) r.push(`el encabezado mide ${enc.offsetHeight} y tapa contenido (previsto ${alto})`);
        document.querySelectorAll('.fallas-en li').forEach(li => {
          const a = li.querySelector('h3'), b = li.querySelector('p');
          if (!a || !b || b.getBoundingClientRect().top < a.getBoundingClientRect().bottom + 3) r.push('título y descripción pegados');
        });
        document.querySelectorAll('img').forEach(i => { if (i.complete && !i.naturalWidth && i.loading !== 'lazy') r.push('imagen rota ' + i.src); });
        return [...new Set(r)];
      });
      ok(!v.length, `${e}: ${v.slice(0, 4).join(' | ')}`);
      if (axe && (w === 390 || w === 1366)) {
        await p.evaluate(axe);
        // Contraste conocido y aceptado: el dueño eligió el verde claro con letras blancas en estos botones (31-dic-2026)
        await p.evaluate(() => { window.VERDES = ['.nav-cta', '.hero-btn-wa', '.btn-wa-form', '.pill-wa', '.pill-map', '.tienda-comprar', '.resena-btn', '.buy'].filter(s => document.querySelector(s)).map(s => [s]); });
        const a = await p.evaluate(() => window.axe.run({ include: [document], exclude: VERDES }, { resultTypes: ['violations'] }).then(r => r.violations.map(v => v.id + ' x' + v.nodes.length + ' ' + v.nodes[0].target)));
        ok(!a.length, `${e}: accesibilidad ${a.join(' | ')}`);
      }
      if (process.env.FOTOS && (w === 390 || w === 1366)) await p.screenshot({ path: path.join(process.env.FOTOS, `${l}-${x.replace(/ /g, '-')}-${w}.png`), fullPage: true });
      await p.close();
    } }));
    await c.close();
  }

  /* 2. Recorrido de un cliente en cada idioma: menú, servicio, formulario, WhatsApp, tienda, ficha */
  if (parte('cliente')) await Promise.all(L.flatMap(l => [[l, false], [l, true]]).map(async ([l, movil]) => {
    const e = `cliente ${l}${movil ? ' celular' : ''}`;
    const c = await contexto(movil ? 390 : 1366, movil ? 844 : 768, movil ? { hasTouch: true, isMobile: true } : {});
    const p = await abrir(c, ruta.inicio(l), e);
    await p.waitForSelector('.tienda-card');
    await p.locator('.nav a[href="#contacto"]').click();
    await p.waitForFunction(() => Math.abs(document.querySelector('#contacto').getBoundingClientRect().top) < innerHeight * .7);
    ok(true);
    // con el teclado: la tarjeta de servicio abre el formulario
    await p.locator('.equipo-card[data-equipo=laptops] .equipo-abrir').focus();
    await p.keyboard.press('Enter');
    ok(await p.locator('#panelDetalle').isVisible(), `${e}: el servicio no abre con el teclado`);
    await p.locator('#btnWhatsapp').click();
    ok(await p.locator('#errorMarca').isVisible() && await p.locator('#errorFalla').isVisible(), `${e}: faltan los mensajes de validación`);
    ok(!(await p.evaluate(() => __abierto.length)), `${e}: abrió WhatsApp con el formulario vacío`);
    await p.locator('#marcaEquipo').selectOption('Lenovo');
    await p.locator('#modeloEquipo').fill('ThinkPad T14 & "Gen 3" +1');
    await p.locator('.casos-master > summary').click();
    await p.locator('.caso-card').first().click();
    ok((await p.locator('#fallaEquipo').inputValue()).startsWith(await p.locator('.caso-card h4').first().innerText()), `${e}: el caso frecuente no se carga en el mensaje`);
    await p.locator('#fallaEquipo').fill(FALLA[l]);
    ok(await p.locator('#errorFalla').isHidden() && await p.locator('#errorMarca').isHidden(), `${e}: el error no desaparece al corregir`);
    await p.locator('#btnWhatsapp').click();
    const u = await p.evaluate(() => __abierto[0]), m = u && new URL(u).searchParams.get('text');
    ok(u && u.startsWith('https://wa.me/50760322222?text='), `${e}: destino de WhatsApp ${u}`);
    ok(m && m.startsWith(SALUDO[l]) && m.includes('Lenovo') && m.includes('ThinkPad T14 & "Gen 3" +1') && m.includes(FALLA[l]) && m.includes('\n\n'), `${e}: mensaje de WhatsApp ${m}`);
    ok(await p.locator('#formEstado a').isVisible(), `${e}: falta la confirmación`);
    if (!movil) console.log(`\n--- WhatsApp ${l} ---\n${m}`);
    await p.locator('#btnVolver').click();
    ok(await p.locator('.equipo-card').nth(3).isVisible(), `${e}: Volver no muestra todos los servicios`);
    // tienda
    const total = await p.locator('.tienda-card').count();
    ok(total === (movil ? 6 : 8), `${e}: ${total} productos por página`);
    await p.locator('#tiendaBuscar').fill('epson 544');
    await p.waitForFunction(() => document.querySelectorAll('.tienda-card').length === 5);
    ok(true);
    const compra = new URL(await p.locator('.tienda-comprar').first().getAttribute('href')).searchParams.get('text');
    const nombre = await p.locator('.tienda-nombre').first().textContent();
    ok(compra.includes(nombre) && /\d+\.\d\d/.test(compra), `${e}: mensaje de compra ${compra}`);
    await p.locator('#tiendaBuscar').fill('zzzz');
    await p.waitForSelector('#tiendaVacio:visible'); ok(true);
    await p.locator('#tiendaBuscar').fill('');
    await p.waitForSelector('.tienda-card');
    await p.locator('.tienda-chip[data-cat=TV]').click();
    ok((await p.locator('.pag-info').innerText()).includes('16'), `${e}: filtro TV`);
    await p.locator('.pag-num').nth(1).click();
    ok(await p.locator('.pag-num.activo').innerText() === '2', `${e}: paginación`);
    await p.locator('.tienda-nombre').first().click({ position: { x: 14, y: 12 } });
    await p.waitForSelector('.pinfo');
    ok(await p.evaluate(() => document.documentElement.lang) === HTML[l], `${e}: la ficha cambia de idioma`);
    await p.locator('.volver').click(); await p.waitForSelector('.tienda-card');
    ok(new URL(p.url()).pathname === ruta.inicio(l), `${e}: volver a la tienda lleva a ${p.url()}`);
    await c.close();
  }));

  /* 3. Selector: desde cada página y cada idioma a los otros tres, sin salir de la página equivalente */
  if (parte('selector')) {
  const c = await contexto(390, 844);
  await Promise.all(L.map(async a => { for (const x in ruta) for (const b of L) {
    if (a === b) continue;
    const e = `selector ${x} ${a}->${b}`, p = await abrir(c, ruta[x](a), e);
    ok((await p.locator('.idioma summary').innerText()).trim() === NOMBRE[a], `${e}: nombre del idioma actual`);
    await p.locator('.idioma summary').click();
    ok((await p.locator('.idioma-lista a').allInnerTexts()).map(t => t.trim()).sort().join() === Object.values(NOMBRE).sort().join(), `${e}: opciones`);
    await p.locator('.idioma-lista a', { hasText: NOMBRE[b] }).click();
    await p.waitForLoadState();
    ok(new URL(p.url()).pathname === ruta[x](b), `${e}: llegó a ${p.url()}`);
    await p.close();
  } }));
  // conserva la sección y lo escrito
  {
    const p = await abrir(c, '/', 'selector con datos');
    await p.waitForSelector('.tienda-card');
    await p.locator('.equipo-card[data-equipo=impresoras]').click();
    await p.locator('#marcaEquipo').selectOption('Epson');
    await p.locator('#modeloEquipo').fill('L3250');
    await p.locator('#fallaEquipo').fill('Imprime con líneas');
    await p.locator('#tiendaBuscar').fill('canon');
    await p.evaluate(() => document.querySelector('#faq').scrollIntoView({ behavior: 'instant' }));
    await p.locator('.idioma summary').click();
    await p.locator('.idioma-lista a[lang=ja]').click();
    await p.waitForSelector('.tienda-card');
    ok(p.url().endsWith('/ja/#faq'), 'al cambiar de idioma no conserva la sección: ' + p.url());
    ok(await p.locator('#modeloEquipo').inputValue() === 'L3250' && await p.locator('#marcaEquipo').inputValue() === 'Epson' && await p.locator('#fallaEquipo').inputValue() === 'Imprime con líneas', 'al cambiar de idioma se pierde el formulario');
    ok(await p.locator('#tiendaBuscar').inputValue() === 'canon', 'al cambiar de idioma se pierde la búsqueda');
    await p.close();
  }
  // 404 en el idioma de la dirección
  for (const l of L) {
    const p = await c.newPage(); await p.goto(B + (l === 'es' ? '/no-existe' : `/${l}/no-existe`));
    ok(await p.locator('.aviso').count() === 1 && (await p.locator('.aviso').getAttribute('lang')).startsWith(l), `404 ${l}`);
    await p.close();
  }
  await c.close();
  }

  /* 4. Respaldo: si falta una traducción se ve el español y queda anotado, no se oculta */
  if (parte('respaldo')) {
    const c = await contexto(1366, 768), p = await c.newPage(), avisos = [];
    p.on('console', m => avisos.push(m.text()));
    await p.route('**/en/productos.json*', r => r.fulfill({ json: {} }));
    await p.route('**/en/servicios.js*', async r => r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(path.join(raiz, 'en/servicios.js'), 'utf8').replace(/usar: '[^']*',/, '') }));
    await p.goto(B + '/en/'); await p.waitForSelector('.tienda-card');
    ok(avisos.some(a => a.includes('textos.usar')) && avisos.some(a => a.includes('producto ')), 'el respaldo no avisa');
    ok(await p.locator('.tienda-nombre').first().getAttribute('lang') === 'es', 'el nombre sin traducir no se marca como español');
    await c.close();
  }

  await nav.close(); servidor.close();
  console.log(`\n${bien} pruebas correctas, ${mal.length} con fallo`);
  process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
