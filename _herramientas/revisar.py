#!/usr/bin/env python3
"""Revisión sin navegador de los cuatro idiomas. Solo usa Python.

  python3 _herramientas/revisar.py            # comprueba y sale con error si algo falla
  python3 _herramientas/revisar.py --matriz matriz.csv   # además guarda la matriz de traducciones

Comprueba: claves faltantes, textos sin traducir, páginas equivalentes con la misma estructura, enlaces internos,
canonical y hreflang recíprocos, sitemap, JSON-LD, teléfono, precios y codificación."""
import csv, json, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

RAIZ = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogo
WEB = 'https://panarepara.com/'
COD = {'es': 'es', 'en': 'en', 'zh': 'zh-CN', 'ja': 'ja'}
SERV = {'laptop': 'reparacion-de-laptops', 'macbook': 'reparacion-de-macbook', 'tv': 'reparacion-de-televisores',
        'printer': 'reparacion-de-impresoras', 'bose-speaker': 'reparacion-de-bocinas-bose'}
GUIAS = ['cambio-de-pantalla-de-laptop', 'laptop-no-enciende', 'laptop-no-carga', 'mantenimiento-de-laptop']   # solo en español, a propósito
fallos, avisos, total = [], [], 0

def ok(cond, msg):
    global total
    total += 1
    if not cond: fallos.append(msg)

VACIAS = {'meta', 'link', 'img', 'input', 'br', 'source', 'path', 'ellipse', 'circle', 'rect'}
class Pagina(HTMLParser):
    def __init__(s, ruta):
        super().__init__()
        s.ruta, s.textos, s.enlaces, s.ids, s.alt, s.etiquetas, s.pila = ruta, [], [], set(), {}, {}, []
        s.sin_alt = 0; s.canon = s.lang = None; s.ld = []; s.meta = {}; s.titulo = ''
        s.feed((RAIZ / ruta).read_bytes().decode('utf-8'))
    def handle_starttag(s, t, a):
        a = dict(a); s.etiquetas[t] = s.etiquetas.get(t, 0) + 1
        ajeno = bool(s.pila and s.pila[-1][1]) or (t != 'html' and 'lang' in a)  # texto marcado en otro idioma
        if t not in VACIAS: s.pila.append((t, ajeno, a.get('type')))
        if t == 'html': s.lang = a.get('lang')
        if 'id' in a: s.ids.add(a['id'])
        if t == 'link' and a.get('rel') == 'canonical': s.canon = a['href']
        if t == 'link' and a.get('rel') == 'alternate' and 'hreflang' in a: s.alt[a['hreflang']] = a['href']
        if t == 'meta': s.meta[a.get('name') or a.get('property')] = a.get('content')
        if t == 'img' and 'alt' not in a: s.sin_alt += 1
        for k in ('href', 'src'):
            if a.get(k): s.enlaces.append(a[k])
        for k in ('alt', 'aria-label', 'title', 'placeholder'):
            if a.get(k) and not ajeno: s.textos.append((t + '.' + k, a[k]))
    def handle_endtag(s, t):
        while s.pila and s.pila.pop()[0] != t: pass
    def handle_data(s, d):
        t, ajeno, tipo = s.pila[-1] if s.pila else ('', False, None)
        d = ' '.join(d.split())
        if not d: return
        if t == 'script':
            if tipo == 'application/ld+json': s.ld.append(d)
        elif t == 'title': s.titulo = d
        elif t != 'style' and not ajeno: s.textos.append((t, d))

def ruta(l, tipo, x=''):
    if tipo == 'inicio': return 'index.html' if l == 'es' else f'{l}/index.html'
    if tipo == 'contacto': return 'contacto/index.html' if l == 'es' else f'{l}/contact/index.html'
    if tipo == 'tienda': return catalogo.ruta(l, x) + 'index.html'
    if tipo == 'servicio': return f'{SERV[x]}/index.html' if l == 'es' else f'{l}/{x}-repair/index.html'
    return f'producto/{x}' if l == 'es' else f'{l}/product/{x}'

productos = json.loads((RAIZ / 'productos.json').read_text('utf-8'))
grupos = [('inicio', '')] + [('servicio', s) for s in SERV] + [('contacto', '')] + [('tienda', c) for c in catalogo.RUTA] + [('producto', Path(p['img']).stem + '.html') for p in productos]
pag = {}
for g in grupos:
    for l in COD:
        r = ruta(l, *g)
        ok((RAIZ / r).exists(), f'falta la página {r}')
        if (RAIZ / r).exists(): pag[r] = Pagina(r)

for x in GUIAS: pag[f'{x}/index.html'] = Pagina(f'{x}/index.html')

# 1. Textos sin traducir
ESPANOL = re.compile(r'[¿¡ñ]|\b(?:el|los|las|una|para|con|por|del|que|tu|tus|nuestr[oa]s?|equipos?|reparaci[oó]n|escr[ií]benos|servicios?|tienda|contacto|precio|c[oó]digo|marca|falla|enviar|buscar|horario|lunes|s[aá]bado)\b', re.I)
LUGAR = re.compile(r'Centro Comercial El Dorado|El Dorado|Torre Norte|Nivel Amarillo|Local 52A|Español|T-CON')
for r, p in pag.items():
    l = r.split('/')[0] if r.split('/')[0] in COD else 'es'
    ok(p.lang.split('-')[0] == l and (l == 'es' or p.lang == COD[l]), f'{r}: lang="{p.lang}"')
    textos = p.textos + [('title', p.titulo), ('description', p.meta.get('description') or '')]
    for t, x in textos:
        y = LUGAR.sub('', x)
        if l != 'es': ok(not ESPANOL.search(y), f'{r}: español en <{t}>: {x[:80]}')
        if l in ('en', 'es'): ok(not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', y), f'{r}: caracteres CJK en <{t}>: {x[:80]}')
        if l == 'zh': ok(not re.search(r'[\u3040-\u30ff]', y), f'{r}: japonés en <{t}>: {x[:80]}')
        if l == 'zh': ok(not re.search(r'[個機電腦維價開關點擊們]', y), f'{r}: chino tradicional en <{t}>: {x[:80]}')
    # 2. Metadatos, un solo H1 y JSON-LD válido
    ok(p.etiquetas.get('h1') == 1, f'{r}: {p.etiquetas.get("h1", 0)} H1')
    ok(p.titulo and p.meta.get('description'), f'{r}: sin título o descripción')
    for d in p.ld:
        try: json.loads(d); ok(True, '')
        except ValueError as x: ok(False, f'{r}: JSON-LD inválido: {x}')
    # 3. Enlaces internos, anclas y teléfono
    html = (RAIZ / r).read_text('utf-8')
    if '/product' not in '/' + r and '/shop/' not in r and not r.startswith('tienda/'):   # las fichas llevan números de parte con la misma forma
        ok(all(n == '6032-2222' for n in re.findall(r'(?<![\d-])[2-9]\d{3}-\d{4}(?![\d-])', html)), f'{r}: teléfono visible distinto')
    for h in p.enlaces:
        if h.startswith(('http:', 'https:', 'tel:', 'data:', 'mailto:')) and not h.startswith(WEB):
            if 'wa.me' in h or h.startswith('tel:'):
                ok('50760322222' in h, f'{r}: teléfono distinto: {h[:60]}')
                try: ok('\ufffd' not in unquote(h, errors='strict'), f'{r}: codificación de WhatsApp')
                except UnicodeDecodeError: ok(False, f'{r}: codificación de WhatsApp')
            continue
        u = urlparse(urljoin(WEB + r, h))
        d = unquote(u.path.lstrip('/')); d = d + 'index.html' if d == '' or d.endswith('/') else d
        ok((RAIZ / d).exists(), f'{r}: enlace roto {h}')
        if u.fragment and d in pag: ok(u.fragment in pag[d].ids, f'{r}: ancla inexistente {h}')

# 4. Páginas equivalentes: misma estructura, hreflang recíproco
publica = lambda r: WEB + re.sub(r'index\.html$', '', r)
for g in grupos:
    es = pag[ruta('es', *g)]
    esperado = {COD[l]: publica(ruta(l, *g)) for l in COD}; esperado['x-default'] = publica(ruta('es', *g))
    for l in COD:
        r = ruta(l, *g); p = pag.get(r)
        if not p: continue
        ok(p.canon == publica(r), f'{r}: canonical {p.canon}')
        ok(p.alt == esperado, f'{r}: hreflang no coincide')
        # Los servicios tienen contenido propio por idioma: solo deben coincidir los formularios y controles
        propias = () if g[0] == 'servicio' else ('section', 'ol', 'h2', 'h3')
        for t in ('form', 'select', 'textarea', 'input', 'button', 'video', 'article', *propias):
            ok(p.etiquetas.get(t, 0) == es.etiquetas.get(t, 0), f'{r}: <{t}> {p.etiquetas.get(t, 0)} y en español {es.etiquetas.get(t, 0)}')

# 5. Claves de los formularios y la tienda, y nombres de productos
def aplanar(o, pre=''):
    if isinstance(o, dict): return {k2: v2 for k, v in o.items() for k2, v2 in aplanar(v, f'{pre}.{k}' if pre else k).items()}
    if isinstance(o, list): return {k2: v2 for i, v in enumerate(o) for k2, v2 in aplanar(v, f'{pre}[{i}]').items()}
    return {pre: str(o)}
js = subprocess.run(['node', str(Path(__file__).with_name('claves.js'))], capture_output=True, text=True, encoding='utf-8')
ok(js.returncode == 0, 'claves.js: ' + js.stderr[-300:])
claves = {l: aplanar(v) for l, v in json.loads(js.stdout or '{}').items()}
matriz = []
for k in claves.get('es', {}):
    fila = [k] + [claves[l].get(k, '') for l in COD]; matriz.append(fila)
    for l, v in zip(COD, fila[1:]): ok(v, f'traducción pendiente ({l}): {k}')
nombres = {l: json.loads((RAIZ / l / 'productos.json').read_text('utf-8')) for l in ('en', 'zh', 'ja')}
for p in productos:
    c = p['codigo']; fila = ['producto.' + c, p['nombre']] + [nombres[l].get(c, '') for l in nombres]; matriz.append(fila)
    for l in COD:
        r = ruta(l, 'producto', Path(p['img']).stem + '.html')
        if l != 'es':
            ok(nombres[l].get(c), f'traducción pendiente ({l}): producto {c}')
        ld = json.loads(pag[r].ld[0])
        ok(float(ld['offers']['price']) == p['precio'] and f'{p["precio"]:.2f}' in pag[r].meta['description'], f'{r}: el precio no coincide con el catálogo')
for l in nombres: ok(not set(nombres[l]) - {p['codigo'] for p in productos}, f'{l}/productos.json tiene códigos que ya no existen')

# 6. Sitemap
sm = (RAIZ / 'sitemap.xml').read_text('utf-8'); urls = re.findall(r'<loc>([^<]+)', sm)
ok(len(urls) == len(set(urls)), 'sitemap con direcciones repetidas')
esperadas = {publica(ruta(l, *g)) for g in grupos for l in COD} | {WEB + x + '/' for x in GUIAS}
ok(esperadas <= set(urls), f'faltan en el sitemap: {sorted(esperadas - set(urls))[:3]}')
ok('zh-Hans' not in sm, 'sitemap con zh-Hans')

# 8. SEO de todas las páginas publicadas (también detecta páginas nuevas que nadie agregó a las listas)
def ancho(t): return sum(2 if ord(c) > 0x2e7f else 1 for c in t)   # chino y japonés ocupan el doble en Google
fuera = {'404.html'}
todas = {str(f.relative_to(RAIZ)).replace('\\', '/') for f in RAIZ.rglob('*.html') if not str(f.relative_to(RAIZ)).startswith(('_', 'radio', '.'))} - fuera
ok(todas == set(pag), f'páginas sin revisar o que faltan: {sorted(todas ^ set(pag))[:5]}')
idioma = lambda r: r.split('/')[0] if r.split('/')[0] in ('en', 'zh', 'ja') else 'es'
titulos, descripciones, entrantes = {}, {}, {r: 0 for r in pag}
for r, p in pag.items():
    d = p.meta.get('description') or ''
    ok(p.titulo not in titulos, f'{r}: mismo título que {titulos.get(p.titulo)}'); titulos[p.titulo] = r
    ok(d not in descripciones, f'{r}: misma descripción que {descripciones.get(d)}'); descripciones[d] = r
    ok('noindex' not in (p.meta.get('robots') or ''), f'{r}: no se puede indexar')
    ok(publica(r) in urls, f'{r}: no está en el sitemap')
    ok(p.canon == publica(r), f'{r}: canonical {p.canon}')
    ok(not p.sin_alt, f'{r}: {p.sin_alt} imágenes sin alt')
    ok(p.ld, f'{r}: sin datos estructurados')
    if r not in {ruta(l, 'inicio') for l in COD} | {ruta(l, 'contacto') for l in COD}: ok(any('BreadcrumbList' in x for x in p.ld), f'{r}: sin BreadcrumbList')
    if ancho(p.titulo) > 70: avisos.append(f'{r}: título largo ({ancho(p.titulo)})')
    if '/product' not in '/' + r: ok(50 <= ancho(d) <= 175, f'{r}: descripción de {ancho(d)}')
    for h in set(p.enlaces):
        u = urlparse(urljoin(WEB + r, h))
        if u.netloc != 'panarepara.com': continue
        x = unquote(u.path.lstrip('/')); x = x + 'index.html' if x == '' or x.endswith('/') else x
        if x in entrantes and x != r and idioma(x) == idioma(r): entrantes[x] += 1
for r, n in entrantes.items(): ok(n, f'{r}: página huérfana, nadie la enlaza en su idioma')
ok(set(urls) == {publica(r) for r in pag}, f'el sitemap no coincide con las páginas: {sorted(set(urls) ^ {publica(r) for r in pag})[:3]}')

# 7. Codificación
for f in [*pag, 'productos.json', 'feed.xml', 'sitemap.xml', '404.html', 'i18n.js', 'tienda.js', 'web5V2.js', 'idioma.js', *(f'{l}/servicios.js' for l in nombres)]:
    b = (RAIZ / f).read_bytes()
    try: x = b.decode('utf-8'); ok('\ufffd' not in x and not re.search(r'Ã[¡©­³º±]|â€', x), f'{f}: caracteres dañados')
    except UnicodeDecodeError: ok(False, f'{f}: no es UTF-8')

if '--matriz' in sys.argv:
    with open(sys.argv[sys.argv.index('--matriz') + 1], 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['Clave', 'Español', 'English', '简体中文', '日本語'])
        for g in grupos[:7 + len(catalogo.RUTA)]:   # páginas: textos en el mismo orden en los cuatro idiomas
            t = {l: pag[ruta(l, *g)].titulo for l in COD}; d = {l: pag[ruta(l, *g)].meta.get('description') for l in COD}
            n = '.'.join(filter(None, g)); w.writerow([n + '.title', *t.values()]); w.writerow([n + '.description', *d.values()])
        w.writerows(matriz)
print(f'{total - len(fallos)} de {total} comprobaciones correctas en {len(pag)} páginas; {len(matriz)} claves x 4 idiomas')
for f in fallos[:60]: print('  FALLO', f)
if avisos: print(f'  {len(avisos)} avisos de título largo (Google puede cortarlo):', *avisos[:5], sep='\n    ')
sys.exit(bool(fallos))
