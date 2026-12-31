/* Textos en japonés. Los mensajes de WhatsApp van también en español para que el taller los entienda. */
window.PR_IDIOMA = {
  textos: {
    marca: "メーカーを選択",
    usar: "メッセージに入れる →",
    modelo: "例：機器のメーカーと機種",
    falla: "症状を簡単にご記入ください",
    fotoAlt: "パナマシティのPanaReparaで行った修理",
    verFoto: "写真を見る ",
    mensaje: d => "こんにちは、PanaReparaさん。/ Hola, PanaRepara." + '\n\n' +
      `Servicio / サービス: ${d.equipo || 'No especificado'}\n` +
      `Marca / メーカー: ${d.marca || 'No especificada'}\n` +
      `Modelo / 機種: ${d.modelo || 'No especificado'}\n` +
      `Falla / 症状: ${d.falla || 'No indicó la falla'}\n\n` +
      "詳細と見積もりをお願いします。/ Quisiera más información y una cotización.\n(Sitio web en japonés)"
  },
  tienda: {
    cats: {"Todas": "すべて", "Tintas": "インク", "Toners": "トナー", "Laptop": "ノートパソコン", "TV": "テレビ"},
    error: "商品一覧を読み込めませんでした。WhatsAppでお問い合わせください。",
    anterior: "前のページ", siguiente: "次のページ", pagina: "ページ ",
    info: (p, tp, n) => `${p} / ${tp} ページ · 全${n}商品`,
    ver: "見る：", comprar: "WhatsAppで購入", moneda: '$',
    msg: (p, precio) => `こんにちは、購入を希望します / Hola, me interesa comprar:\n${p.nombre}\nCódigo / コード: ${p.codigo || ''}\nPrecio / 価格: $${precio}\n¿Está disponible? / 在庫はありますか？\n(Sitio web en japonés)`
  },
  servicios: {
    televisores: {
      nombre: "Televisores / テレビ修理", marcas: ["Samsung", "LG"],
      ejemploModelo: "例：Samsung UN55TU7000 / LG 50UP7750",
      ejemploFalla: "例：映らない、画面が暗い、電源が入らない、線が出る、音が出ないなど",
      casos: [
        { titulo: "テレビが映らない", valor: "TV sin imagen / テレビが映らない", texto: "バックライト、LEDバー、ドライバー、電源を点検します。" },
        { titulo: "テレビの電源が入らない", valor: "TV no enciende / テレビの電源が入らない", texto: "待機回路、ヒューズ、一次電源、破損部品を検査します。" },
        { titulo: "音は出るが映らない", valor: "TV con sonido pero sin video / 音は出るが映らない", texto: "パネル、T-CON、バックライト、メイン基板を検査します。" }
      ]
    },
    laptops: {
      nombre: "Laptops / ノートパソコン修理", marcas: ["Dell", "HP", "Asus", "Lenovo", "MacBook"],
      ejemploModelo: "例：HP Pavilion 15 / MacBook Air 2017",
      ejemploFalla: "例：電源が入らない、充電できない、画面が真っ暗、過熱、キーボードの不具合、動作が遅いなど",
      casos: [
        { titulo: "電源が入らない", valor: "Laptop no enciende / 電源が入らない", texto: "電源入力、充電回路、一次電源を点検します。" },
        { titulo: "画面が映らない", valor: "Laptop sin video / 画面が映らない", texto: "メモリ、BIOS、液晶、ケーブル、グラフィックを検査します。" },
        { titulo: "過熱", valor: "Sobrecalentamiento / 過熱", texto: "予防保守、清掃、熱伝導グリスの交換を行います。" }
      ]
    },
    impresoras: {
      nombre: "Impresoras / プリンター修理", marcas: ["Epson", "HP", "Canon"],
      ejemploModelo: "例：Epson L3250 / Canon G2110",
      ejemploFalla: "例：黒が印刷されない、線が入る、カートリッジを認識しない、廃インクパッドのエラー、電源が入らないなど",
      casos: [
        { titulo: "ヘッド交換", valor: "Cambio de cabezal / ヘッド交換", texto: "線が入る、色が出ないプリンターのヘッドを交換してテストします。" },
        { titulo: "内部清掃", valor: "Limpieza profunda / 内部清掃", texto: "内部、クリーニング部、インク供給系の清掃と保守を行います。" },
        { titulo: "廃インクパッドのエラー", valor: "Error de almohadillas / 廃インクパッドのエラー", texto: "Epsonプリンターの診断、保守、リセットを行います。" }
      ]
    },
    bocinas: {
      nombre: "Bocinas Bose / Boseスピーカー修理", marcas: ["Bose"],
      ejemploModelo: "例：Bose SoundLink Flex / Bose S1 Pro",
      ejemploFalla: "例：充電できない、電源が入らない、音が割れる、Bluetoothが不安定、音が出ないなど",
      casos: [
        { titulo: "充電できない", valor: "Bocina no carga / 充電できない", texto: "バッテリー、充電端子、電源回路を点検します。" },
        { titulo: "音が割れる", valor: "Audio distorsionado / 音が割れる", texto: "スピーカーユニット、アンプ、内部回路を検査します。" },
        { titulo: "Bluetoothが不安定", valor: "Bluetooth inestable / Bluetoothが不安定", texto: "Bluetoothモジュールとその電源を点検します。" }
      ]
    }
  }
};
