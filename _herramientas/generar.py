#!/usr/bin/env python3
"""Genera lo que se repite en los cuatro idiomas a partir del catálogo.

  python3 _herramientas/generar.py

- en|zh|ja/product/CODIGO.html : ficha de cada producto (nombres en en|zh|ja/productos.json)
- producto/CODIGO.html         : agrega o actualiza el menú de idiomas, los hreflang, la ruta de navegación y el consejo de compra
- en|zh|ja/contact/index.html  : página de enlaces de contacto, a partir de contacto/index.html
- tienda/, en|zh|ja/shop/      : páginas de la tienda por categoría (textos en catalogo.py)
- sitemap.xml                  : fichas, tienda y contacto con sus cuatro idiomas

El precio y el código salen siempre de productos.json. Se puede ejecutar las veces que haga falta.
Las carpetas que empiezan con "_" no se publican en GitHub Pages.
"""
import html, json, re, sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogo

RAIZ = Path(__file__).resolve().parent.parent
WEB = 'https://panarepara.com/'
WA = '50760322222'
IDIOMAS = {'es': ('es', 'Español'), 'en': ('en', 'English'), 'zh': ('zh-CN', '简体中文'), 'ja': ('ja', '日本語')}
e = lambda t: html.escape(t, quote=True)

T = {
 'es': {'cambiar': 'Cambiar idioma'},
 'en': {
  'cambiar': 'Change language', 'cats': {'Tintas': 'Ink', 'Toners': 'Toner', 'Laptop': 'Laptop', 'TV': 'TV'},
  'titulo': '{n} | Price in Panama', 'locale': 'en_US', 'inicio': 'PanaRepara — home',
  'desc': '{n}: ${p} at PanaRepara, El Dorado, Panama City, Panama. Check availability and order via WhatsApp at +507 6032-2222.',
  'iva': 'Price in US dollars, at par with the balboa (B/.). Check availability via WhatsApp.',
  'comprar': 'Buy via WhatsApp', 'volver': '← See more products', 'original': 'Catalog name in Spanish:', 'codigo': 'Code:',
  'loc': 'Available at <strong>PanaRepara</strong> · Centro Comercial El Dorado (El Dorado Mall), Torre Norte, Nivel Amarillo, Local 52A, Panama City, Panama',
  'msg': 'Hello PanaRepara, I would like to buy:\n{n}\nCode: {c}\nPrice: ${p}\nIs it available?\n(English website)'},
 'zh': {
  'cambiar': '切换语言', 'cats': {'Tintas': '墨水', 'Toners': '硒鼓/碳粉', 'Laptop': '笔记本电脑', 'TV': '电视'},
  'titulo': '{n} | 巴拿马价格', 'locale': 'zh_CN', 'inicio': 'PanaRepara — 首页',
  'desc': '{n}：${p}，巴拿马城 El Dorado 购物中心 PanaRepara 有售。请通过 WhatsApp +507 6032-2222 确认库存并订购。',
  'iva': '价格以美元计算，与巴波亚（B/.）等值。请通过 WhatsApp 确认是否有货。',
  'comprar': '通过 WhatsApp 购买', 'volver': '← 查看更多商品', 'original': '西班牙语商品名：', 'codigo': '编号：',
  'loc': '<strong>PanaRepara</strong> 有售 · Centro Comercial El Dorado（El Dorado 购物中心），Torre Norte，Nivel Amarillo，Local 52A，巴拿马城',
  'msg': '您好，我想购买 / Hola, me interesa comprar:\n{n}\n{o}\n编号 / Código: {c}\n价格 / Precio: ${p}\n有货吗？/ ¿Está disponible?\n(Sitio web en chino)'},
 'ja': {
  'cambiar': '言語を変更', 'cats': {'Tintas': 'インク', 'Toners': 'トナー', 'Laptop': 'ノートパソコン', 'TV': 'テレビ'},
  'titulo': '{n} | パナマでの価格', 'locale': 'ja_JP', 'inicio': 'PanaRepara — ホーム',
  'desc': '{n}：${p}。パナマシティのエルドラド・モール内、PanaReparaで販売しています。在庫確認とご注文はWhatsApp（+507 6032-2222）で承ります。',
  'iva': '価格は米ドルです（バルボア B/. と等価）。在庫はWhatsAppでご確認ください。',
  'comprar': 'WhatsAppで購入', 'volver': '← ほかの商品を見る', 'original': 'スペイン語の商品名：', 'codigo': '商品コード：',
  'loc': '取扱店：<strong>PanaRepara</strong> · Centro Comercial El Dorado（エルドラド・モール）、Torre Norte、Nivel Amarillo、Local 52A、パナマシティ',
  'msg': 'こんにちは。次の商品の購入を希望します。/ Hola, me interesa comprar:\n{n}\n{o}\n商品コード / Código: {c}\n価格 / Precio: ${p}\n在庫はありますか？/ ¿Está disponible?\n(Sitio web en japonés)'},
}

GLOBO = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></g></svg>')

def menu(l, rutas):
    """Menú de idiomas; rutas = {idioma: ruta relativa a la página actual}"""
    cod, nombre = IDIOMAS[l]
    items = ''.join(f'<a href="{r}" hreflang="{IDIOMAS[k][0]}" lang="{IDIOMAS[k][0]}"{" aria-current=" + chr(34) + "true" + chr(34) if k == l else ""}>{IDIOMAS[k][1]}</a>'
                    for k, r in rutas.items())
    sep = '：' if l in ('zh', 'ja') else ': '
    return (f'<details class="idioma"><summary class="nav-idioma" aria-label="{T[l]["cambiar"]}{sep}{nombre}">{GLOBO}<span>{nombre}</span></summary>'
            f'<div class="idioma-lista">{items}</div></details>')

def ruta_ficha(l, arch):
    return f'producto/{arch}' if l == 'es' else f'{l}/product/{arch}'

def hreflang(rutas):
    return '\n'.join([f'<link rel="alternate" hreflang="{IDIOMAS[k][0]}" href="{WEB}{r}">' for k, r in rutas.items()] +
                     [f'<link rel="alternate" hreflang="x-default" href="{WEB}{rutas["es"]}">'])

def corto(n):
    """Primera parte del nombre, para el título de la pestaña y Google"""
    for q in (' – Clearance', ' – 清仓', ' – 在庫処分'):   # sin esto el título repite el del producto normal
        if n.endswith(q): return corto(n[:-len(q)]) + q
    s = n.split(' – ')[0]
    if len(s) < 20: s = ' – '.join(n.split(' – ')[:2])
    return s if len(s) <= 70 else re.sub(r'[,，\s][^,，\s]*$', '', s[:70])

def ficha(l, p, nombre, base):
    t, cod, c, pr = T[l], IDIOMAS[l][0], p['codigo'], f'{p["precio"]:.2f}'
    arch = Path(p['img']).stem + '.html'
    rutas = {k: ruta_ficha(k, arch) for k in IDIOMAS}
    url = WEB + rutas[l]
    desc = t['desc'].format(n=corto(nombre), p=pr)
    ld = dict(base)
    ld.update(name=nombre, description=t['desc'].format(n=nombre, p=pr))
    ld['offers'] = dict(base['offers'], url=url, price=pr)
    wa = quote(t['msg'].format(n=nombre, o=p['nombre'], c=c, p=pr), safe='')
    sel = {k: '../../' + r for k, r in rutas.items()}
    return f'''<!doctype html>
<html lang="{cod}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['titulo'].format(n=corto(nombre)))}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
{hreflang(rutas)}
<meta property="og:type" content="product">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:title" content="{e(nombre)} | PanaRepara">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{WEB}{p['img']}">
<meta property="og:url" content="{url}">
<meta property="product:price:amount" content="{pr}">
<meta property="product:price:currency" content="USD">
<link rel="icon" type="image/png" sizes="48x48" href="../../images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&amp;family=Poppins:wght@700;800&amp;display=swap">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1).replace('</', '<\\/')}
</script>
<link rel="stylesheet" href="../../producto.css?v=3">
</head>
<body>
<header class="top"><a class="marca" href="../" aria-label="{t['inicio']}">PANA<span class="accent">REPARA</span></a>{menu(l, sel)}</header>
<main class="wrap">
  <article class="card">
    <div class="pimg"><img src="../../{p['img']}" alt="{e(nombre)}"></div>
    <div class="pinfo">
      <span class="cat">{t['cats'][p['cat']]}</span>
      <h1>{e(nombre)}</h1>
      <p class="original">{t['original']} <span lang="es">{e(p['nombre'])}</span><br>{t['codigo']} {e(c)}</p>
      <div class="precio">${pr}</div>
      <p class="iva">{t['iva']}</p>
      <a class="buy" href="https://wa.me/{WA}?text={wa}" target="_blank" rel="noopener noreferrer">{t['comprar']}</a>
      <a class="volver" href="../#tienda">{t['volver']}</a>
      <p class="loc">{t['loc']} · <a href="tel:+{WA}">+507 6032-2222</a></p>
    </div>
  </article>
</main>
<script src="../../idioma.js?v=2" defer></script>
</body>
</html>
'''

def ficha_es(s, arch):
    """Agrega a la ficha en español el menú de idiomas, los hreflang y la hoja de estilos común"""
    rutas = {k: ruta_ficha(k, arch) for k in IDIOMAS}
    s = re.sub(r'<link rel="alternate" hreflang="[^>]*>\n', '', s)
    s = re.sub(r'(<link rel="canonical"[^>]*>\n)', lambda m: m[1] + hreflang(rutas) + '\n', s, count=1)
    s = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="../producto.css?v=3">', s, count=1, flags=re.S)
    s = s.replace('producto.css?v=1"', 'producto.css?v=3"')
    sel = menu('es', {k: '../' + r for k, r in rutas.items()})
    s = re.sub(r'<(?:div|header) class="top">.*?</(?:div|header)>\n(?=<(?:div|main) class="wrap">)',
               lambda m: f'<header class="top"><a class="marca" href="../" aria-label="PanaRepara — inicio">PANA<span class="accent">REPARA</span></a>{sel}</header>\n', s, count=1, flags=re.S)
    s = s.replace('<div class="wrap">', '<main class="wrap">').replace('</article>\n</div>', '</article>\n</main>')
    s = s.replace('href="../index.html#tienda"', 'href="../#tienda"')
    if 'idioma.js' not in s: s = s.replace('</body>', '<script src="../idioma.js?v=2" defer></script>\n</body>')
    return s

CONTACTO = {
 'en': [('Contacto y Ubicación | PanaRepara, El Dorado, Panamá', 'Contact & Directions | PanaRepara, Panama City, Panama'),
  ('WhatsApp y teléfono +507 6032-2222. Centro Comercial El Dorado, Torre Norte, Nivel Amarillo, local 52A, Ciudad de Panamá. Lunes a sábado, 10:30 am a 7:00 pm.', 'Message us in English on WhatsApp or call +507 6032-2222. El Dorado Mall, Torre Norte, Nivel Amarillo, Unit 52A, Panama City, Panama. Mon to Sat, 10:30 am to 7 pm.'),
  ('Electrónica avanzada y microsoldadura. WhatsApp, Instagram, web y ubicación.', 'Advanced electronics and microsoldering. WhatsApp, Instagram, website and location.'),
  ('Electrónica avanzada y microsoldadura', 'Advanced electronics and microsoldering'), ('Contacto y ubicación de PanaRepara', 'Contact and directions to PanaRepara'), ('Local 52A, Ciudad de Panamá<br>', 'Local 52A, Panama City, Panama<br>'),
  ('Hola%2C%20quiero%20consultar%20por%20una%20reparaci%C3%B3n', quote('Hello, I would like to ask about a repair. (English website)', safe='')),
  ('· Escríbenos', '· Message us'), ('Nuestra web', 'Our website'), ('>Ubicación<', '>Location<'), ('Abrir en Maps', 'Open in Maps'),
  ('Lunes a sábado', 'Monday to Saturday'), ('Logo de PanaRepara', 'PanaRepara logo')],
 'zh': [('Contacto y Ubicación | PanaRepara, El Dorado, Panamá', '联系方式和地址 | PanaRepara 巴拿马城维修店'),
  ('WhatsApp y teléfono +507 6032-2222. Centro Comercial El Dorado, Torre Norte, Nivel Amarillo, local 52A, Ciudad de Panamá. Lunes a sábado, 10:30 am a 7:00 pm.', 'WhatsApp 和电话 +507 6032-2222，可发中文消息。地址：巴拿马城 Centro Comercial El Dorado，Torre Norte，Nivel Amarillo，Local 52A。周一至周六 10:30–19:00。'),
  ('Electrónica avanzada y microsoldadura. WhatsApp, Instagram, web y ubicación.', '精密电子维修与微焊接。WhatsApp、Instagram、网站和地址。'),
  ('Electrónica avanzada y microsoldadura', '精密电子维修与微焊接'), ('Contacto y ubicación de PanaRepara', 'PanaRepara 联系方式和地址'), ('Local 52A, Ciudad de Panamá<br>', 'Local 52A, 巴拿马城<br>'),
  ('Hola%2C%20quiero%20consultar%20por%20una%20reparaci%C3%B3n', quote('您好，我想咨询维修。\nHola, quiero consultar por una reparación.\n(Sitio web en chino)', safe='')),
  ('· Escríbenos', '· 发送消息'), ('Nuestra web', '我们的网站'), ('>Ubicación<', '>地址<'), ('Abrir en Maps', '在地图中打开'),
  ('Lunes a sábado', '周一至周六'), ('10:30 am – 7:00 pm', '10:30–19:00'), ('Logo de PanaRepara', 'PanaRepara 标志')],
 'ja': [('Contacto y Ubicación | PanaRepara, El Dorado, Panamá', 'お問い合わせ・アクセス | PanaRepara パナマシティ'),
  ('WhatsApp y teléfono +507 6032-2222. Centro Comercial El Dorado, Torre Norte, Nivel Amarillo, local 52A, Ciudad de Panamá. Lunes a sábado, 10:30 am a 7:00 pm.', 'WhatsApp・電話 +507 6032-2222。パナマシティのCentro Comercial El Dorado、Torre Norte、Nivel Amarillo、Local 52A。月〜土 10:30〜19:00。日本語のメッセージも送れます。'),
  ('Electrónica avanzada y microsoldadura. WhatsApp, Instagram, web y ubicación.', '高度な電子機器修理とマイクロはんだ付け。WhatsApp、Instagram、ウェブサイト、所在地。'),
  ('Electrónica avanzada y microsoldadura', '高度な電子機器修理とマイクロはんだ付け'), ('Contacto y ubicación de PanaRepara', 'PanaReparaへのお問い合わせ・アクセス'), ('Local 52A, Ciudad de Panamá<br>', 'Local 52A, パナマシティ<br>'),
  ('Hola%2C%20quiero%20consultar%20por%20una%20reparaci%C3%B3n', quote('こんにちは。修理について相談したいです。\nHola, quiero consultar por una reparación.\n(Sitio web en japonés)', safe='')),
  ('· Escríbenos', '· メッセージを送る'), ('Nuestra web', 'ウェブサイト'), ('>Ubicación<', '>所在地<'), ('Abrir en Maps', 'マップで開く'),
  ('Lunes a sábado', '月曜〜土曜'), ('10:30 am – 7:00 pm', '10:30〜19:00'), ('Logo de PanaRepara', 'PanaReparaのロゴ')],
}

def contactos():
    f = RAIZ / 'contacto/index.html'
    s = f.read_text('utf-8')
    rutas = {'es': 'contacto/', 'en': 'en/contact/', 'zh': 'zh/contact/', 'ja': 'ja/contact/'}
    # el logo iba incrustado en el HTML (el mismo archivo que contacto/logo.png)
    s = re.sub(r'<img class="logo" src="data:[^"]*"[^>]*>', '<img class="logo" src="logo.png" alt="Logo de PanaRepara" width="900" height="202">', s)
    if 'producto.css' not in s:
        s = s.replace('<style>', '<link rel="stylesheet" href="../producto.css?v=3">\n<style>', 1)
        s = s.replace('</body>', '<script src="../idioma.js?v=2" defer></script>\n</body>')
    s = s.replace('<div class="wrap">', '<main class="wrap">').replace('</div>\n<script', '</main>\n<script')
    s = re.sub(r'<body[^>]*>\n(?:<header.*?</header>\n)?', lambda m: '<body class="contacto">\n<header class="top solo-idioma">' + menu('es', {k: '../' + r for k, r in rutas.items()}) + '</header>\n', s, count=1, flags=re.S)
    s = re.sub(r'<link rel="alternate" hreflang="[^>]*>\n', '', s)
    s = re.sub(r'(<link rel="canonical"[^>]*>\n)', lambda m: m[1] + hreflang(rutas) + '\n', s, count=1)
    s = s.replace('producto.css?v=1"', 'producto.css?v=3"')
    f.write_text(s, 'utf-8')
    for l, reglas in CONTACTO.items():
        x = s
        for a, b in reglas:
            assert a in x, (l, a)
            x = x.replace(a, b)
        x = x.replace('lang="es-PA"', f'lang="{IDIOMAS[l][0]}"', 1)
        x = re.sub(r'(<header class="top solo-idioma">).*?(</header>)', lambda m: m[1] + menu(l, {k: '../../' + r for k, r in rutas.items()}) + m[2], x, flags=re.S)
        x = x.replace('src="logo.png"', 'src="../../contacto/logo.png"').replace('"../images/', '"../../images/').replace('"../producto.css', '"../../producto.css').replace('"../idioma.js', '"../../idioma.js')
        x = x.replace(f'<link rel="canonical" href="{WEB}contacto/">', f'<link rel="canonical" href="{WEB}{rutas[l]}">').replace(f'og:url" content="{WEB}contacto/"', f'og:url" content="{WEB}{rutas[l]}"').replace(f'"url": "{WEB}contacto/"', f'"url": "{WEB}{rutas[l]}"')
        x = x.replace('"inLanguage": "es"', f'"inLanguage": "{IDIOMAS[l][0]}"').replace(f'href="{WEB}"', f'href="{WEB}{l}/"').replace('<span>panarepara.com</span>', f'<span>panarepara.com/{l}</span>')
        d = RAIZ / rutas[l]
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(x, 'utf-8')

def sitemap(archivos):
    f = RAIZ / 'sitemap.xml'
    s = f.read_text('utf-8').replace('zh-Hans', 'zh-CN')
    fechas = dict(re.findall(r'<url><loc>([^<]+/(?:producto|product)/[^<]+)</loc><lastmod>([^<]+)', s))
    previas = dict(re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]+)', s))
    s = re.sub(r'  <url><loc>[^<]+/(?:producto|product|tienda|shop|contacto|contact)/.*?</url>\n', '', s)
    hoy, filas = date.today().isoformat(), []
    nuevas = not any('/en/product/' in u for u in fechas)
    for rutas in [{k: catalogo.ruta(k, c) for k in IDIOMAS} for c in catalogo.RUTA] + [{'es': 'contacto/', 'en': 'en/contact/', 'zh': 'zh/contact/', 'ja': 'ja/contact/'}]:
        alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{WEB}{r}"/>' for h, r in [(IDIOMAS[k][0], r) for k, r in rutas.items()] + [('x-default', rutas['es'])])
        filas += [f'  <url><loc>{WEB}{r}</loc><lastmod>{previas.get(WEB + r, hoy)}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority>{alt}</url>\n' for r in rutas.values()]
    for a in archivos:
        rutas = {k: ruta_ficha(k, a) for k in IDIOMAS}
        alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{WEB}{r}"/>' for h, r in [(IDIOMAS[k][0], r) for k, r in rutas.items()] + [('x-default', rutas['es'])])
        for k, r in rutas.items():
            fecha = hoy if nuevas else fechas.get(WEB + r, hoy)
            filas.append(f'  <url><loc>{WEB}{r}</loc><lastmod>{fecha}</lastmod><changefreq>monthly</changefreq><priority>{"0.7" if k == "es" else "0.6"}</priority>{alt}</url>\n')
    f.write_text(s.replace('</urlset>', ''.join(filas) + '</urlset>'), 'utf-8')

def main():
    productos = json.loads((RAIZ / 'productos.json').read_text('utf-8'))
    faltan, archivos = [], []
    nombres_en = json.loads((RAIZ / 'en/productos.json').read_text('utf-8'))
    titulos, todos = {l: {} for l in IDIOMAS}, {'en': nombres_en}
    for l in ('en', 'zh', 'ja'):
        nombres = json.loads((RAIZ / l / 'productos.json').read_text('utf-8'))
        destino = RAIZ / l / 'product'
        destino.mkdir(exist_ok=True)
        for p in productos:
            arch = Path(p['img']).stem + '.html'
            es = (RAIZ / 'producto' / arch).read_text('utf-8')
            base = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', es, re.S)[1])
            n = nombres.get(p['codigo'])
            if not n:
                faltan.append(f'{l}: {p["codigo"]}')
                n = p['nombre']
            titulos[l][p['codigo']] = corto(n)
            dir_ = ruta_ficha(l, arch)
            (destino / arch).write_text(catalogo.en_ficha(ficha(l, p, n, base), l, p, nombres_en[p['codigo']], dir_, corto(n)), 'utf-8')
            if l == 'en': archivos.append(arch)
    for p, a in zip(productos, archivos):
        f = RAIZ / 'producto' / a
        s = ficha_es(f.read_text('utf-8'), a)
        c = titulos['es'][p['codigo']] = html.unescape(re.search(r'<title>(.*?)</title>', s)[1]).split(' | ')[0]
        f.write_text(catalogo.en_ficha(s, 'es', p, nombres_en[p['codigo']], ruta_ficha('es', a), c), 'utf-8')
    catalogo.paginas(productos, todos, titulos, ruta_ficha)
    contactos()
    sitemap(archivos)
    print(f'{len(archivos)} productos en 4 idiomas')
    if faltan:
        print('TRADUCCIONES PENDIENTES (se usó el nombre en español):', *faltan, sep='\n  ')
        return 1

if __name__ == '__main__':
    sys.exit(main())
