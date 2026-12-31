/* Textos en japonés. Los mensajes de WhatsApp van también en español para que el taller los entienda. */
window.PR_IDIOMA = {
  textos: {
    marca: "メーカーを選択",
    usar: "メッセージに追加 →",
    modelo: "例：機器のメーカーと機種",
    falla: "症状を簡単にご記入ください",
    enviado: "メッセージを入力した状態でWhatsAppを開きました。内容を確認して送信してください。", abrir: "開かない場合はこちらをタップしてください。",
    // Una descripción por foto, de galeria-04.jpg a galeria-23.jpg
    fotos: ["作業台に並ぶ電子基板と分解した機器の部品", "分解したノートパソコンの前でピンセットに挟んだヒンジ", "色ごとのチューブが付いたプリンターのインク供給部", "ノートパソコンとインク注射器の横に置いた、カバーを開けたCanonプリンター", "バッテリーを取り出して分解したSonyのポータブルスピーカー", "基板が見えるように開けたBoseのサウンドドック", "点検のため分解したBrotherの複合機", "エルドラド・モール内のPanaReparaの店舗入口", "エルドラド・モールの黄色の階の通路", "エルドラド・モール北棟の入口", "店舗へ向かう北棟の通路", "北棟1階の黄色い案内板", "作業台で起動しているMacBook Pro", "カラーのテストページを印刷したCanonプリンター", "カウンターに置いたAndroid TVボックス", "ノートパソコンとマザーボードを載せた高度診断の案内", "カラーのテストページを印刷したEpsonプリンター", "箱入りのFire TV Stick 4K Max", "箱入りのRoku Streaming Stick HD", "箱入りのRoku Express 4K+"],
    fotoAlt: "パナマシティのPanaReparaで行った修理",
    verFoto: "写真を見る ",
    mensaje: d => "PanaRepara ご担当者様 / Hola, PanaRepara." + '\n\n' +
      `サービス / Servicio: ${d.equipo || '未記入 / No especificado'}\n` +
      `メーカー / Marca: ${d.marca || '未記入 / No especificada'}\n` +
      `機種 / Modelo: ${d.modelo || '未記入 / No especificado'}\n` +
      `症状 / Falla: ${d.falla || '未記入 / No indicó la falla'}\n\n` +
      "詳細と見積もりをお願いします。/ Quisiera más información y una cotización.\n(Sitio web en japonés)"
  },
  tienda: {
    cats: {"Todas": "すべて", "Tintas": "インク", "Toners": "トナー", "Laptop": "ノートパソコン", "TV": "テレビ"},
    error: "商品一覧を読み込めませんでした。WhatsAppでお問い合わせください。",
    anterior: "前のページ", siguiente: "次のページ", pagina: "ページ ",
    info: (p, tp, n) => `${p} / ${tp} ページ · 全${n}商品`,
    comprar: "WhatsAppで購入", moneda: '$',
    msg: (p, precio) => `こんにちは。次の商品の購入を希望します。/ Hola, me interesa comprar:\n${p.nombre}\n${p.original}\n商品コード / Código: ${p.codigo || ''}\n価格 / Precio: $${precio}\n在庫はありますか？/ ¿Está disponible?\n(Sitio web en japonés)`
  },
  servicios: {
    televisores: {
      nombre: "テレビ修理 / Televisores", marcas: ["Samsung", "LG"],
      ejemploModelo: "例：Samsung UN55TU7000 / LG 50UP7750",
      ejemploFalla: "例：映らない、画面が暗い、電源が入らない、線が出る、音が出ないなど",
      casos: [
        { titulo: "テレビが映らない", valor: "テレビが映らない / TV sin imagen", texto: "バックライト、LEDバー、ドライバー、電源を点検します。" },
        { titulo: "テレビの電源が入らない", valor: "テレビの電源が入らない / TV no enciende", texto: "待機回路、ヒューズ、一次電源、破損部品を検査します。" },
        { titulo: "音は出るが映らない", valor: "音は出るが映らない / TV con sonido pero sin video", texto: "パネル、T-CON、バックライト、メイン基板を検査します。" }
      ]
    },
    laptops: {
      nombre: "ノートパソコン修理 / Laptops", marcas: ["Dell", "HP", "Asus", "Lenovo", "MacBook"],
      ejemploModelo: "例：HP Pavilion 15 / MacBook Air 2017",
      ejemploFalla: "例：電源が入らない、充電できない、画面が真っ暗、過熱、キーボードの不具合、動作が遅いなど",
      casos: [
        { titulo: "電源が入らない", valor: "電源が入らない / Laptop no enciende", texto: "電源入力、充電回路、一次電源を点検します。" },
        { titulo: "画面が映らない", valor: "画面が映らない / Laptop sin video", texto: "メモリ、BIOS、液晶、ケーブル、グラフィックを検査します。" },
        { titulo: "本体が異常に熱くなる", valor: "本体が異常に熱くなる / Sobrecalentamiento", texto: "予防メンテナンス、清掃、熱伝導グリスの交換を行います。" }
      ]
    },
    impresoras: {
      nombre: "プリンター修理 / Impresoras", marcas: ["Epson", "HP", "Canon"],
      ejemploModelo: "例：Epson L3250 / Canon G2110",
      ejemploFalla: "例：黒が印刷されない、線が入る、カートリッジを認識しない、廃インクパッドのエラー、電源が入らないなど",
      casos: [
        { titulo: "ヘッド交換", valor: "ヘッド交換 / Cambio de cabezal", texto: "線が入る、色が出ないプリンターのヘッドを交換してテストします。" },
        { titulo: "内部清掃", valor: "内部清掃 / Limpieza profunda", texto: "内部、クリーニング部、インク供給系の清掃とメンテナンスを行います。" },
        { titulo: "廃インクパッドのエラー", valor: "廃インクパッドのエラー / Error de almohadillas", texto: "Epsonプリンターの診断、メンテナンス、リセットを行います。" }
      ]
    },
    bocinas: {
      nombre: "Boseスピーカー修理 / Bocinas Bose", marcas: ["Bose"],
      ejemploModelo: "例：Bose SoundLink Flex / Bose S1 Pro",
      ejemploFalla: "例：充電できない、電源が入らない、音が割れる、Bluetoothが不安定、音が出ないなど",
      casos: [
        { titulo: "充電できない", valor: "充電できない / Bocina no carga", texto: "バッテリー、充電端子、電源回路を点検します。" },
        { titulo: "音が割れる", valor: "音が割れる / Audio distorsionado", texto: "スピーカーユニット、アンプ、内部回路を検査します。" },
        { titulo: "Bluetoothが不安定", valor: "Bluetoothが不安定 / Bluetooth inestable", texto: "Bluetoothモジュールとその電源を点検します。" }
      ]
    }
  }
};
