"""Páginas de la tienda por categoría (HTML fijo, en los cuatro idiomas) y ruta de navegación de las fichas.

Lo usa generar.py. Cada categoría tiene título, descripción e introducción propios en cada idioma.
El encabezado y el pie salen de la página de laptops del mismo idioma, para que el sitio se vea igual."""
import html, json, posixpath, re
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

RAIZ = Path(__file__).resolve().parent.parent
WEB = 'https://panarepara.com/'
COD = {'es': 'es', 'en': 'en', 'zh': 'zh-CN', 'ja': 'ja'}
MOLDE = {'es': 'reparacion-de-laptops/', 'en': 'en/laptop-repair/', 'zh': 'zh/laptop-repair/', 'ja': 'ja/laptop-repair/'}
BASE = {'es': 'tienda/', 'en': 'en/shop/', 'zh': 'zh/shop/', 'ja': 'ja/shop/'}
RUTA = {'': ('', ''), 'baterias': ('baterias-para-laptop/', 'laptop-batteries/'), 'laptops': ('laptops-y-accesorios/', 'laptops/'),
        'tintas': ('tintas/', 'ink/'), 'toner': ('toner/', 'toner/'), 'tv': ('accesorios-tv/', 'tv/')}
CATS = [c for c in RUTA if c]
e = lambda t: html.escape(t, quote=True)

def ruta(l, c): return BASE[l] + RUTA[c][0 if l == 'es' else 1]

def categoria(p, en):
    if p['cat'] == 'Laptop': return 'baterias' if 'Battery' in en else 'laptops'
    return {'Tintas': 'tintas', 'Toners': 'toner', 'TV': 'tv'}[p['cat']]

def grupo(c, en):
    if c == 'laptops':
        for g, r in (('mac', r'^Apple'), ('bolsos', r'Sleeve|Briefcase|Backpack'), ('repuestos', r'Fan|Keyboard|Motherboard|Charger')):
            if re.search(r, en): return g
        return 'equipos'
    if c == 'tv': return 'controles' if 'Remote' in en else 'soportes' if 'Mount' in en else 'otros'
    if c == 'baterias' and 'MacBook' in en: return 'MacBook'
    m = re.search(r'\b(Dell|HP|Asus|Acer|Toshiba|Epson|Canon|Brother|Lexmark|Kyocera|Samsung|Ricoh)\b', en)
    return m[1] if m else 'otros'

ORDEN = ['mac', 'equipos', 'repuestos', 'bolsos', 'controles', 'soportes', 'HP', 'Dell', 'Asus', 'Acer', 'MacBook', 'Toshiba', 'Epson', 'Canon', 'Brother', 'Lexmark', 'Kyocera', 'Samsung', 'Ricoh', 'otros']
GRUPO = {
 'es': {'baterias': 'Baterías para laptop {}', 'MacBook': 'Baterías para MacBook', 'tintas': 'Tinta {}', 'toner': 'Tóner y tambores {}', 'mac': 'MacBook', 'equipos': 'Laptops y computadoras', 'repuestos': 'Repuestos y cargadores', 'bolsos': 'Mochilas, maletines y fundas', 'controles': 'Controles remotos', 'soportes': 'Soportes de pared', 'otros': 'Otros productos'},
 'en': {'baterias': '{} laptop batteries', 'MacBook': 'MacBook batteries', 'tintas': '{} ink', 'toner': '{} toner and drums', 'mac': 'MacBook computers', 'equipos': 'Laptops and computers', 'repuestos': 'Parts and chargers', 'bolsos': 'Backpacks, briefcases and sleeves', 'controles': 'Remote controls', 'soportes': 'TV wall mounts', 'otros': 'More products'},
 'zh': {'baterias': '{}笔记本电池', 'MacBook': 'MacBook 电池', 'tintas': '{}墨水', 'toner': '{}硒鼓、碳粉和感光鼓', 'mac': 'MacBook 电脑', 'equipos': '笔记本电脑和台式一体机', 'repuestos': '配件和充电器', 'bolsos': '电脑背包、手提包和内胆包', 'controles': '电视遥控器', 'soportes': '电视壁挂支架', 'otros': '其他商品'},
 'ja': {'baterias': '{}ノートパソコン用バッテリー', 'MacBook': 'MacBook用バッテリー', 'tintas': '{}インク', 'toner': '{}トナー・ドラム', 'mac': 'MacBook本体', 'equipos': 'ノートパソコン・一体型パソコン', 'repuestos': '部品・充電器', 'bolsos': 'バックパック・ビジネスバッグ・スリーブ', 'controles': 'テレビ用リモコン', 'soportes': 'テレビ壁掛け金具', 'otros': 'その他の商品'}}
MARCA_ZH = {'Dell': '戴尔 Dell ', 'HP': '惠普 HP ', 'Asus': '华硕 Asus ', 'Acer': '宏碁 Acer ', 'Toshiba': '东芝 Toshiba ', 'Epson': '爱普生 Epson ', 'Canon': '佳能 Canon ', 'Brother': '兄弟 Brother ', 'Lexmark': '利盟 Lexmark ', 'Kyocera': '京瓷 Kyocera ', 'Samsung': '三星 Samsung ', 'Ricoh': '理光 Ricoh '}

# (nombre corto, título, descripción, H1, introducción, consejo de la ficha, (texto del enlace, servicio))
X = {
 'es': {
  '': ('Tienda', 'Tienda de Baterías, Tinta, Tóner y Repuestos | PanaRepara Panamá', 'Catálogo con precios: baterías para laptop, tinta y tóner, laptops, MacBook y accesorios de TV. Retira en El Dorado, Ciudad de Panamá. Pide por WhatsApp.', 'Tienda de repuestos, tinta y tóner en Panamá', 'Todos los productos tienen precio y código. Elige una categoría, abre el producto y escríbenos por WhatsApp para confirmar si está disponible.'),
  'baterias': ('Baterías para laptop', 'Baterías para Laptop en Panamá | HP, Dell, Asus, Acer', 'Baterías para laptop HP, Dell, Asus, Acer, Toshiba y MacBook, con precio y código. Compara el código de tu batería y consúltanos por WhatsApp en El Dorado.', 'Baterías para laptop en Panamá', 'Busca tu batería por marca y por el código impreso en su etiqueta, por ejemplo HT03XL, F3YGT o A1466. Hay originales y genéricas; cada una lo indica en su nombre.', 'Compara el código de la etiqueta de tu batería con el de esta. Si no estás seguro, mándanos una foto de la etiqueta por WhatsApp.', ('¿Tu laptop no carga? Mira qué puede ser', 'laptop-no-carga/')),
  'laptops': ('Laptops y accesorios', 'Laptops, MacBook y Accesorios en Panamá | Precios', 'Laptops Asus y Acer, MacBook, cargadores, abanicos, mochilas y maletines con precio. PanaRepara, Centro Comercial El Dorado, Ciudad de Panamá.', 'Laptops, MacBook y accesorios en Panamá', 'Revisa el procesador, la memoria y el almacenamiento en el nombre de cada equipo. Antes de venir, escríbenos para confirmar que lo tenemos.', 'Pregúntanos por WhatsApp si está disponible y si es compatible con tu equipo.', ('Servicio técnico de laptops en El Dorado', 'reparacion-de-laptops/')),
  'tintas': ('Tinta para impresora', 'Tinta para Impresoras Epson, Canon, HP y Brother | Panamá', 'Botellas y cartuchos de tinta Epson 544, 664 y 555, Canon GI-11 y GI-190, HP GT53 y Brother BT5001, con precio. Consulta por WhatsApp en El Dorado, Panamá.', 'Tinta para impresoras Epson, Canon, HP y Brother en Panamá', 'Encuentra la tinta por su número, como Epson 544, Canon GI-11 o Brother BT5001. También hay cabezales y cartuchos de mantenimiento Canon.', 'El número de tinta que usa tu impresora sale en la botella o el cartucho anterior y en el manual. Compáralo antes de comprar.', ('¿Imprime con líneas? Reparación de impresoras', 'reparacion-de-impresoras/')),
  'toner': ('Tóner y tambores', 'Tóner y Tambores Canon, HP, Brother y Lexmark en Panamá', 'Tóner y tambores para impresoras láser Canon, HP, Brother, Lexmark, Kyocera y Samsung, con precio y número de parte. Pregunta por el tuyo en El Dorado.', 'Tóner y tambores para impresoras láser en Panamá', 'El tóner es el polvo que imprime. El tambor es una pieza aparte en muchas impresoras. Busca el tuyo por el número de parte del cartucho que tienes instalado.', 'Compara este número de parte con el del cartucho o tambor que tienes instalado.', ('Reparación de impresoras HP, Canon y Epson', 'reparacion-de-impresoras/')),
  'tv': ('Accesorios para TV', 'Controles y Soportes para TV en Panamá | Premier, LG', 'Control para TV Premier y LG, controles universales, soportes de pared, cajilla digital y cables, con precio. PanaRepara, El Dorado, Ciudad de Panamá.', 'Controles, soportes y accesorios para TV en Panamá', 'Para un control remoto, dinos la marca del televisor. Para un soporte, revisa las pulgadas y el peso que aguanta.', 'Escríbenos la marca, el modelo y las pulgadas de tu televisor para confirmar que te sirve.', ('Reparación de televisores Samsung y LG', 'reparacion-de-televisores/'))},
 'en': {
  '': ('Shop', 'Laptop Batteries, Ink, Toner & Parts in Panama City, Panama', 'Browse laptop batteries, printer ink, toner, laptops and TV accessories with prices in US dollars. Pick up at the El Dorado Mall, Panama City, Panama.', 'Laptop parts, ink and toner in Panama City, Panama', 'Every item shows its price in US dollars and its part number. Choose a category, open the item and message us on WhatsApp in English to check stock before you come.'),
  'baterias': ('Laptop batteries', 'Laptop Batteries in Panama City, Panama | HP, Dell, MacBook', 'Need a replacement laptop battery in Panama? HP, Dell, Asus, Acer, Toshiba and MacBook batteries by part number, priced in US dollars. Check stock on WhatsApp.', 'Replacement laptop batteries in Panama City, Panama', 'Match the part number printed on your old battery, such as HT03XL, F3YGT or A1466. We list original and generic batteries, and each name says which one it is.', 'Match this part number with the one printed on your old battery. Not sure? Send us a photo of the label on WhatsApp.', ('Laptop not charging? See our laptop repair service', 'en/laptop-repair/')),
  'laptops': ('Laptops and accessories', 'Buy a Laptop or MacBook in Panama City, Panama | Prices', 'Asus and Acer laptops, MacBooks, USB-C chargers, fans, backpacks and sleeves with prices in US dollars at PanaRepara, El Dorado Mall, Panama City, Panama.', 'Laptops, MacBooks and accessories in Panama City, Panama', 'Each listing shows the processor, memory and storage. If the keyboard language matters to you, ask us before buying.', 'Ask us on WhatsApp about stock, keyboard language and compatibility before you buy.', ('Laptop repair in the El Dorado Mall', 'en/laptop-repair/')),
  'tintas': ('Printer ink', 'Printer Ink in Panama City, Panama | Epson, Canon, HP', 'Epson 544, 664 and 555, Canon GI-11 and GI-190, HP GT53 and Brother BT5001 ink with US dollar prices. Ink sold in Panama can use different numbers: ask us.', 'Printer ink in Panama City, Panama', 'Ink numbers can change from one region to another, so a printer bought abroad may use a different code. Send us your printer model and we will help you check.', 'Ink numbers can vary by region. Compare this one with your old bottle or cartridge, or send us your printer model.', ('Printing with lines? See our printer repair service', 'en/printer-repair/')),
  'toner': ('Toner and drums', 'Laser Toner & Drums in Panama | Canon, HP, Brother, Lexmark', 'Laser toner and drum units for Canon, HP, Brother, Lexmark, Kyocera and Samsung printers, listed by part number with US dollar prices. Panama City, Panama.', 'Laser toner and drum units in Panama City, Panama', 'Toner is the powder that prints. On many printers the drum is a separate part. Search by the part number on the cartridge you have installed.', 'Compare this part number with the one on the cartridge or drum you have installed.', ('Office printer problem? See printer repair', 'en/printer-repair/')),
  'tv': ('TV accessories', 'TV Remotes & Wall Mounts in Panama City, Panama', 'Universal remotes, Premier and LG remotes, TV wall mounts, a digital converter box and cables, priced in US dollars. PanaRepara, El Dorado Mall.', 'TV remotes, wall mounts and accessories in Panama City, Panama', 'For a remote, tell us the TV brand. For a mount, check the screen size and the weight it can hold.', 'Send us your TV brand, model and screen size to confirm that it fits.', ('Samsung and LG TV repair', 'en/tv-repair/'))},
 'zh': {
  '': ('在线商店', '巴拿马电脑配件、墨水和硒鼓商店 | PanaRepara', '笔记本电池、打印机墨水、硒鼓碳粉、笔记本电脑和电视配件，全部标明美元价格。巴拿马城 El Dorado 购物中心自取，可用中文通过 WhatsApp 咨询。', '巴拿马城电脑配件、墨水和硒鼓商店', '每件商品都有美元价格和编号。先选择分类，再打开商品，通过 WhatsApp 确认是否有货。消息会附上西班牙语，方便店员理解。'),
  'baterias': ('笔记本电池', '巴拿马笔记本电池 | 惠普、戴尔、华硕、MacBook 电池价格', '在巴拿马更换笔记本电池：惠普、戴尔、华硕、宏碁、东芝和 MacBook 电池，按电池型号查找，标明美元价格。请通过 WhatsApp 确认库存。', '巴拿马城笔记本电池', '请按旧电池标签上的型号查找，例如 HT03XL、F3YGT 或 A1466。商品名称会注明“原装”或“兼容”。', '请核对旧电池标签上的型号是否与本商品一致。不确定时，可通过 WhatsApp 发送标签照片。', ('笔记本充不进电？查看维修服务', 'zh/laptop-repair/')),
  'laptops': ('笔记本电脑和配件', '巴拿马买笔记本电脑和 MacBook | 价格与配件', '华硕、宏碁笔记本电脑、MacBook、充电器、风扇和电脑包，标明配置和美元价格。PanaRepara，巴拿马城 El Dorado 购物中心。', '巴拿马城笔记本电脑、MacBook 和配件', '商品名称列出处理器、内存和硬盘容量。当地销售的电脑多为西班牙语键盘，购买前请先向我们确认键盘布局和系统语言。', '购买前请通过 WhatsApp 确认库存、键盘布局以及是否兼容您的设备。', ('巴拿马笔记本电脑维修', 'zh/laptop-repair/')),
  'tintas': ('打印机墨水', '巴拿马打印机墨水 | 爱普生 544、佳能 GI-11、惠普', '爱普生 544、664、555，佳能 GI-11、GI-190，惠普 GT53，兄弟 BT5001 墨水，标明美元价格。美洲版墨水编号与中国不同，欢迎咨询。', '巴拿马城打印机墨水', '同一品牌的墨水在不同地区编号不同。从中国带来的打印机可能使用其他型号的墨水，请先把打印机型号发给我们核对。', '不同地区的墨水编号可能不同。购买前请核对旧墨水瓶或墨盒上的编号。', ('打印有横线？查看打印机维修', 'zh/printer-repair/')),
  'toner': ('硒鼓、碳粉和感光鼓', '巴拿马激光打印机硒鼓和碳粉 | 佳能、惠普、兄弟', '佳能、惠普、兄弟、利盟、京瓷和三星激光打印机的硒鼓、碳粉和感光鼓，按零件编号列出美元价格。适合办公室和商店，巴拿马城自取。', '巴拿马城激光打印机硒鼓、碳粉和感光鼓', '很多打印机的碳粉盒和感光鼓是分开的。请按机器里现有耗材上的编号查找。', '请核对机器里现有硒鼓或感光鼓上的编号是否一致。', ('巴拿马打印机维修', 'zh/printer-repair/')),
  'tv': ('电视配件', '巴拿马电视遥控器和壁挂支架 | PanaRepara', '万能遥控器、Premier 和 LG 电视遥控器、电视壁挂支架、数字机顶盒和连接线，标明美元价格。巴拿马城 El Dorado 购物中心。', '巴拿马城电视遥控器、支架和配件', '购买遥控器请告诉我们电视品牌；购买支架请核对屏幕尺寸和承重。', '请把电视品牌、型号和尺寸发给我们，确认是否适用。', ('巴拿马三星和 LG 电视维修', 'zh/tv-repair/'))},
 'ja': {
  '': ('オンラインショップ', 'パナマのパソコン部品・インク・トナー販売 | PanaRepara', 'ノートパソコン用バッテリー、インク、トナー、パソコン本体、テレビ用品を米ドル価格で掲載。パナマシティのエルドラド・モールで受け取れます。', 'パナマシティのパソコン部品・インク・トナー販売', 'すべての商品に米ドル価格と商品コードを記載しています。分類を選んで商品を開き、ご来店前にWhatsAppで在庫をご確認ください。メッセージにはスペイン語も併記されます。'),
  'baterias': ('ノートパソコン用バッテリー', 'パナマのノートパソコン用バッテリー | HP・Dell・MacBook', 'パナマでノートパソコンのバッテリー交換品をお探しの方へ。HP、Dell、Asus、Acer、東芝、MacBook用を型番と米ドル価格で掲載。在庫はWhatsAppで。', 'パナマシティのノートパソコン用バッテリー', '今お使いのバッテリーのラベルにある型番（例：HT03XL、F3YGT、A1466）でお探しください。純正品か互換品かは商品名に記載しています。', '今お使いのバッテリーのラベルにある型番と一致するかご確認ください。不明な場合は、ラベルの写真をWhatsAppでお送りください。', ('充電できないときは：ノートパソコン修理', 'ja/laptop-repair/')),
  'laptops': ('パソコン本体・周辺用品', 'パナマで買えるノートパソコン・MacBook | 価格一覧', 'Asus・Acerのノートパソコン、MacBook、充電器、ファン、バッグの価格一覧。キーボード配列は購入前にご確認ください。パナマシティのPanaRepara。', 'パナマシティのノートパソコン・MacBook・周辺用品', '商品名にCPU、メモリ、ストレージを記載しています。日本語配列のキーボードとは限りませんので、配列と表示言語はご購入前にお問い合わせください。', '在庫、キーボード配列、お使いの機器との互換性は、ご購入前にWhatsAppでご確認ください。', ('パナマのノートパソコン修理', 'ja/laptop-repair/')),
  'tintas': ('プリンターインク', 'パナマのプリンターインク | Epson・Canon・HP・Brother', 'Epson 544・664・555、Canon GI-11・GI-190、HP GT53、Brother BT5001などを米ドル価格で掲載。日本とは型番が異なるため、機種名でご相談ください。', 'パナマシティのプリンターインク', 'インクの型番は地域によって異なり、日本で購入したプリンターには合わない場合があります。機種名をお送りいただければ、一緒に確認します。', 'インクの型番は地域によって異なります。お使いのボトルやカートリッジの番号と一致するかご確認ください。', ('印刷に線が入るときは：プリンター修理', 'ja/printer-repair/')),
  'toner': ('トナー・ドラム', 'パナマのトナー・ドラム | Canon・HP・Brother・Lexmark', 'Canon、HP、Brother、Lexmark、京セラ、Samsungのレーザープリンター用トナーとドラムを部品番号と米ドル価格で掲載。パナマシティで販売。', 'パナマシティのレーザープリンター用トナー・ドラム', '多くの機種では、トナーとドラムは別々の部品です。現在取り付けているカートリッジの部品番号でお探しください。', '現在取り付けているカートリッジやドラムの部品番号と一致するかご確認ください。', ('パナマのプリンター修理', 'ja/printer-repair/')),
  'tv': ('テレビ用品', 'パナマのテレビ用リモコン・壁掛け金具 | PanaRepara', '汎用リモコン、Premier・LG用リモコン、壁掛け金具、デジタルチューナー、ケーブルを米ドル価格で掲載。パナマシティのエルドラド・モール内。', 'パナマシティのテレビ用リモコン・壁掛け金具', 'リモコンはテレビのメーカー名を、壁掛け金具は対応サイズと耐荷重をご確認ください。', 'テレビのメーカー、型番、画面サイズをお送りいただければ、対応を確認します。', ('パナマのSamsung・LGテレビ修理', 'ja/tv-repair/'))}}
MACBOOK = {'es': ('Reparación de MacBook en El Dorado', 'reparacion-de-macbook/'), 'en': ('MacBook repair in Panama City, Panama', 'en/macbook-repair/'), 'zh': ('巴拿马 MacBook 维修', 'zh/macbook-repair/'), 'ja': ('パナマのMacBook修理', 'ja/macbook-repair/')}
INICIO = {'es': 'Inicio', 'en': 'Home', 'zh': '首页', 'ja': 'ホーム'}
MIGA = {'es': 'Ruta de navegación', 'en': 'Breadcrumb', 'zh': '当前位置', 'ja': '現在の位置'}
VARIOS = {
 'es': {'cats': 'Categorías de la tienda', 'n': '{} productos', 'mas': 'Buscar en todo el catálogo', 'wa': 'Hola PanaRepara, busco un producto: ', 'boton': 'Preguntar por WhatsApp', 'moneda': 'B/. '},
 'en': {'cats': 'Shop by category', 'n': '{} products', 'mas': 'Search the full catalog', 'wa': 'Hello PanaRepara, I am looking for: \n(English website)', 'boton': 'Ask us on WhatsApp', 'moneda': '$'},
 'zh': {'cats': '商品分类', 'n': '{} 件商品', 'mas': '搜索全部商品', 'wa': '您好，我想找这个商品 / Hola, busco este producto: \n(Sitio web en chino)', 'boton': '通过 WhatsApp 咨询', 'moneda': '$'},
 'ja': {'cats': '商品の分類', 'n': '{}点', 'mas': '全商品から検索する', 'wa': 'こんにちは。この商品を探しています / Hola, busco este producto: \n(Sitio web en japonés)', 'boton': 'WhatsAppで問い合わせる', 'moneda': '$'}}

def rel(destino, desde):
    """Enlace relativo entre dos direcciones del sitio (sin la barra inicial)"""
    u = urlparse(destino)
    r = posixpath.relpath('/' + (u.path or ''), '/' + posixpath.dirname(desde))
    if u.path.endswith('/') or not u.path: r = './' if r == '.' else r + '/'
    return r + ('?' + u.query if u.query else '') + ('#' + u.fragment if u.fragment else '')

def reubicar(s, desde, hacia):
    """Copia un trozo de una página a otra carpeta: corrige sus enlaces relativos"""
    def f(m):
        if re.match(r'(https?:|tel:|mailto:|data:|#)', m[2]): return m[0]
        return f'{m[1]}="{rel(urljoin("http://x/" + desde, m[2])[9:], hacia)}"'
    return re.sub(r'\b(href|src)="([^"]*)"', f, s)

def hreflang(rutas):
    return '\n'.join([f'  <link rel="alternate" hreflang="{COD[k]}" href="{WEB}{r}" />' for k, r in rutas.items()] + [f'  <link rel="alternate" hreflang="x-default" href="{WEB}{rutas["es"]}" />'])

def migas_ld(pasos):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': WEB + r} for i, (n, r) in enumerate(pasos, 1)]}

def ld(o): return '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=1).replace('</', '<\\/') + '\n</script>'

def pasos(l, c):
    r = [(INICIO[l], '' if l == 'es' else l + '/'), (X[l][''][0], ruta(l, ''))]
    return r + [(X[l][c][0], ruta(l, c))] if c else r

def armazon(l, destino, titulo, desc, rutas, extra, cuerpo, wa=None):
    """Página completa con el encabezado y el pie del idioma"""
    m = (RAIZ / MOLDE[l] / 'index.html').read_text('utf-8')
    m = reubicar(m, MOLDE[l], destino)
    m = re.sub(r'  <script type="application/ld\+json">.*?</script>\n', '', m, flags=re.S)
    m = re.sub(r'  <link rel="alternate" hreflang=.*?/>\n', '', m)
    m = re.sub(r'<title>.*?</title>', lambda _: f'<title>{e(titulo)}</title>', m)
    for k in ('name="description"', 'property="og:description"'): m = re.sub(f'<meta {k} content="[^"]*"', lambda _: f'<meta {k} content="{e(desc)}"', m)
    m = re.sub(r'<meta property="og:title" content="[^"]*"', lambda _: f'<meta property="og:title" content="{e(titulo)}"', m)
    m = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="{WEB}{destino}"', m)
    m = re.sub(r'  <link rel="canonical"[^>]*>', lambda _: f'  <link rel="canonical" href="{WEB}{destino}" />' + ('\n' + hreflang(rutas) if rutas else ''), m)
    m = m.replace('</head>', extra + '\n</head>')
    if rutas:
        for k, r in rutas.items(): m = re.sub(rf'<a href="[^"]*" hreflang="{COD[k]}"', f'<a href="{rel(r, destino)}" hreflang="{COD[k]}"', m)
    if wa: m = re.sub(r'https://wa\.me/50760322222\?text=[^"]*', 'https://wa.me/50760322222?text=' + quote(wa, safe=''), m)
    return re.sub(r'<main id="contenido">.*?</main>', lambda _: '<main id="contenido">\n' + cuerpo + '\n</main>', m, flags=re.S)

def miga(l, c, destino):
    p = pasos(l, c)
    return f'  <nav class="miga" aria-label="{MIGA[l]}">' + ' › '.join([f'<a href="{rel(r, destino)}">{e(n)}</a>' for n, r in p[:-1]] + [e(p[-1][0])]) + '</nav>\n'

def paginas(productos, nombres, titulos, ruta_ficha):
    """Escribe las 24 páginas. titulos[l][codigo] = nombre corto; ruta_ficha(l, archivo) = dirección de la ficha"""
    por = {c: [p for p in productos if categoria(p, nombres['en'][p['codigo']]) == c] for c in CATS}
    for l in COD:
        v = VARIOS[l]
        for c in RUTA:
            d = ruta(l, c); t = X[l][c]
            wa = 'https://wa.me/50760322222?text=' + quote(v['wa'], safe='')
            b = miga(l, c, d) + f'''  <section class="intro-en tienda-cab">
    <h1>{t[3]}</h1>
    <p>{t[4]}</p>
    <div class="hero-buttons">
      <a class="hero-btn hero-btn-wa" href="{wa}" target="_blank" rel="noopener noreferrer">{v['boton']}</a>
      <a class="hero-btn hero-btn-call" href="{rel(('' if l == 'es' else l + '/') + '#tienda', d)}">{v['mas']}</a>
    </div>
  </section>
'''
            if c:
                gs = {}
                for p in por[c]: gs.setdefault(grupo(c, nombres['en'][p['codigo']]), []).append(p)
                for g in sorted(gs, key=ORDEN.index):
                    n = GRUPO[l].get(g) or GRUPO[l][c].format(MARCA_ZH[g].rstrip() + ' ' if l == 'zh' else g + (' ' if l == 'ja' and False else ''))
                    b += f'  <section class="bloque-en">\n    <h2>{n}</h2>\n    <div class="tienda-grid">\n'
                    for p in sorted(gs[g], key=lambda p: titulos[l][p['codigo']]):
                        f = rel(ruta_ficha(l, Path(p['img']).stem + '.html'), d)
                        b += (f'      <article class="tienda-card"><a class="tienda-img" href="{f}" tabindex="-1" aria-hidden="true"><img src="{rel(p["img"], d)}" alt="" loading="lazy" decoding="async"></a>'
                              f'<div class="tienda-info"><h3 class="tienda-nombre"><a href="{f}">{e(titulos[l][p["codigo"]])}</a></h3><div class="tienda-precio">{v["moneda"]}{p["precio"]:.2f}</div></div></article>\n')
                    b += '    </div>\n  </section>\n'
            b += f'  <nav class="bloque-en" aria-label="{v["cats"]}">\n    <h2>{v["cats"]}</h2>\n    <ul class="fallas-en">\n'
            for k in CATS:
                if k != c: b += f'      <li><h3><a href="{rel(ruta(l, k), d)}">{X[l][k][0]}</a></h3><p>{v["n"].format(len(por[k]))}</p></li>\n'
            b += '    </ul>\n' + (f'    <p class="enlace-servicio"><a href="{rel(t[6][1], d)}">{t[6][0]}</a></p>\n' if c else '') + '  </nav>'
            pagina = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': t[3], 'url': WEB + d, 'inLanguage': COD[l], 'description': t[2], 'about': {'@id': WEB + '#business'}}
            s = armazon(l, d, t[1], t[2], {k: ruta(k, c) for k in COD}, ld(pagina) + '\n' + ld(migas_ld(pasos(l, c))), b, v['wa'])
            (RAIZ / d).mkdir(parents=True, exist_ok=True)
            (RAIZ / d / 'index.html').write_text(s, 'utf-8')

def en_ficha(s, l, p, en, direccion, corto):
    """Agrega a una ficha la ruta de navegación, un consejo de compra y el enlace al servicio relacionado"""
    c = categoria(p, en)
    s = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', s, flags=re.S)
    m = ' › '.join(f'<a href="{rel(r, direccion)}">{e(n)}</a>' for n, r in pasos(l, c))
    s = s.replace('<main class="wrap">\n', f'<main class="wrap">\n<!--seo--><nav class="miga" aria-label="{MIGA[l]}">{m}</nav><!--/seo-->\n', 1)
    txt, enlace = MACBOOK[l] if c == 'baterias' and 'MacBook' in en else X[l][c][6]
    s = re.sub(r'(\n\s*<p class="loc">)', lambda k: f'\n<!--seo--><p class="consejo">{X[l][c][5]} <a href="{rel(enlace, direccion)}">{txt}</a></p><!--/seo-->' + k[1], s, count=1)
    return s.replace('</head>', '<!--seo-->' + ld(migas_ld(pasos(l, c) + [(corto, direccion)])) + '<!--/seo-->\n</head>', 1)
