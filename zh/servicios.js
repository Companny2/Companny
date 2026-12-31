/* Textos en chino. Los mensajes de WhatsApp van también en español para que el taller los entienda. */
window.PR_IDIOMA = {
  textos: {
    marca: "选择品牌",
    usar: "添加到我的消息 →",
    modelo: "例如：设备的品牌和型号",
    falla: "请简单描述故障",
    enviado: "已打开 WhatsApp 并填好消息，请检查后点击发送。", abrir: "没有打开？请点击这里。",
    // Una descripción por foto, de galeria-04.jpg a galeria-23.jpg
    fotos: ["维修台上的电路板和拆开的设备零件", "用镊子夹住的笔记本转轴，后面是拆开的笔记本电脑", "打印机供墨系统和彩色墨管", "拆开的佳能打印机，旁边是笔记本电脑和墨水注射器", "拆开的索尼便携音箱和电池", "拆开的 Bose 音箱底座和电路板", "检修中拆开的兄弟多功能打印机", "El Dorado 购物中心内的 PanaRepara 店面", "El Dorado 购物中心黄色楼层走廊", "El Dorado 购物中心北楼入口", "通往店铺的北楼内部走廊", "北楼一层的黄色指示牌", "维修台上已开机的 MacBook Pro", "佳能打印机和彩色测试页", "柜台上的安卓电视盒", "专业检测海报，图中是笔记本电脑和主板", "爱普生打印机和彩色测试页", "盒装 Fire TV Stick 4K Max", "盒装 Roku Streaming Stick HD", "盒装 Roku Express 4K+"],
    fotoAlt: "PanaRepara 在巴拿马城完成的维修",
    verFoto: "查看照片 ",
    mensaje: d => "您好 PanaRepara。/ Hola, PanaRepara." + '\n\n' +
      `服务 / Servicio: ${d.equipo || '未说明 / No especificado'}\n` +
      `品牌 / Marca: ${d.marca || '未说明 / No especificada'}\n` +
      `型号 / Modelo: ${d.modelo || '未说明 / No especificado'}\n` +
      `故障 / Falla: ${d.falla || '未说明 / No indicó la falla'}\n\n` +
      "请告诉我更多信息和报价。/ Quisiera más información y una cotización.\n(Sitio web en chino)"
  },
  tienda: {
    cats: {"Todas": "全部", "Tintas": "墨水", "Toners": "硒鼓/碳粉", "Laptop": "笔记本电脑", "TV": "电视"},
    error: "无法加载商品目录。请通过 WhatsApp 联系我们。",
    anterior: "上一页", siguiente: "下一页", pagina: "第 ",
    info: (p, tp, n) => `第 ${p} / ${tp} 页 · 共 ${n} 件商品`,
    comprar: "通过 WhatsApp 购买", moneda: '$',
    msg: (p, precio) => `您好，我想购买 / Hola, me interesa comprar:\n${p.nombre}\n${p.original}\n编号 / Código: ${p.codigo || ''}\n价格 / Precio: $${precio}\n有货吗？/ ¿Está disponible?\n(Sitio web en chino)`
  },
  servicios: {
    televisores: {
      nombre: "电视维修 / Televisores", marcas: ["Samsung", "LG"],
      ejemploModelo: "例如：Samsung UN55TU7000 / LG 50UP7750",
      ejemploFalla: "例如：无图像、屏幕暗、不开机、屏幕有线条、无声音等",
      casos: [
        { titulo: "电视无图像", valor: "电视无图像 / TV sin imagen", texto: "检查背光、灯条、驱动和电源。" },
        { titulo: "电视不开机", valor: "电视不开机 / TV no enciende", texto: "检测待机电路、保险丝、初级电源和损坏的元件。" },
        { titulo: "有声音无图像", valor: "有声音无图像 / TV con sonido pero sin video", texto: "检测面板、T-CON、背光和主板。" }
      ]
    },
    laptops: {
      nombre: "笔记本电脑维修 / Laptops", marcas: ["Dell", "HP", "Asus", "Lenovo", "MacBook"],
      ejemploModelo: "例如：HP Pavilion 15 / MacBook Air 2017",
      ejemploFalla: "例如：不开机、不充电、黑屏、过热、键盘故障、运行慢等",
      casos: [
        { titulo: "电脑不开机", valor: "电脑不开机 / Laptop no enciende", texto: "检查电源输入、充电电路和初级供电。" },
        { titulo: "电脑无显示", valor: "电脑无显示 / Laptop sin video", texto: "检测内存、BIOS、屏幕、屏线和显卡。" },
        { titulo: "过热", valor: "过热 / Sobrecalentamiento", texto: "预防性保养、清洁和更换导热硅脂。" }
      ]
    },
    impresoras: {
      nombre: "打印机维修 / Impresoras", marcas: ["Epson", "HP", "Canon"],
      ejemploModelo: "例如：Epson L3250 / Canon G2110",
      ejemploFalla: "例如：黑色打印不出来、打印有条纹、无法识别墨盒、废墨垫报错、不开机等",
      casos: [
        { titulo: "更换打印头", valor: "更换打印头 / Cambio de cabezal", texto: "为打印有条纹或缺色的打印机更换并测试打印头。" },
        { titulo: "深度清洁", valor: "深度清洁 / Limpieza profunda", texto: "内部清洁、清洁单元、供墨系统和保养。" },
        { titulo: "废墨垫报错", valor: "废墨垫报错 / Error de almohadillas", texto: "爱普生打印机的检测、保养和清零。" }
      ]
    },
    bocinas: {
      nombre: "Bose 音箱维修 / Bocinas Bose", marcas: ["Bose"],
      ejemploModelo: "例如：Bose SoundLink Flex / Bose S1 Pro",
      ejemploFalla: "例如：不充电、不开机、声音失真、蓝牙不稳定、无声音等",
      casos: [
        { titulo: "音箱不充电", valor: "音箱不充电 / Bocina no carga", texto: "检查电池、充电接口和供电电路。" },
        { titulo: "声音失真", valor: "声音失真 / Audio distorsionado", texto: "检测喇叭单元、功放和内部系统。" },
        { titulo: "蓝牙不稳定", valor: "蓝牙不稳定 / Bluetooth inestable", texto: "检查蓝牙模块及其供电。" }
      ]
    }
  }
};
