/* Textos en chino. Los mensajes de WhatsApp van también en español para que el taller los entienda. */
window.PR_IDIOMA = {
  textos: {
    marca: "选择品牌",
    usar: "加入我的消息 →",
    modelo: "例如：设备的品牌和型号",
    falla: "请简单描述故障",
    fotoAlt: "PanaRepara 在巴拿马城完成的维修",
    verFoto: "查看照片 ",
    mensaje: d => "您好 PanaRepara。/ Hola, PanaRepara." + '\n\n' +
      `Servicio / 服务: ${d.equipo || 'No especificado'}\n` +
      `Marca / 品牌: ${d.marca || 'No especificada'}\n` +
      `Modelo / 型号: ${d.modelo || 'No especificado'}\n` +
      `Falla / 故障: ${d.falla || 'No indicó la falla'}\n\n` +
      "请告诉我更多信息和报价。/ Quisiera más información y una cotización.\n(Sitio web en chino)"
  },
  tienda: {
    cats: {"Todas": "全部", "Tintas": "墨水", "Toners": "碳粉", "Laptop": "笔记本电脑", "TV": "电视"},
    error: "无法加载商品目录。请通过 WhatsApp 联系我们。",
    anterior: "上一页", siguiente: "下一页", pagina: "第 ",
    info: (p, tp, n) => `第 ${p} / ${tp} 页 · 共 ${n} 件商品`,
    ver: "查看 ", comprar: "通过 WhatsApp 购买", moneda: '$',
    msg: (p, precio) => `您好，我想购买 / Hola, me interesa comprar:\n${p.nombre}\nCódigo / 编号: ${p.codigo || ''}\nPrecio / 价格: $${precio}\n¿Está disponible? / 有货吗？\n(Sitio web en chino)`
  },
  servicios: {
    televisores: {
      nombre: "Televisores / 电视维修", marcas: ["Samsung", "LG"],
      ejemploModelo: "例如：Samsung UN55TU7000 / LG 50UP7750",
      ejemploFalla: "例如：无图像、屏幕暗、不开机、屏幕有线条、无声音等",
      casos: [
        { titulo: "电视无图像", valor: "TV sin imagen / 电视无图像", texto: "检查背光、灯条、驱动和电源。" },
        { titulo: "电视不开机", valor: "TV no enciende / 电视不开机", texto: "检测待机电路、保险丝、初级电源和损坏的元件。" },
        { titulo: "有声音无图像", valor: "TV con sonido pero sin video / 有声音无图像", texto: "检测面板、T-CON、背光和主板。" }
      ]
    },
    laptops: {
      nombre: "Laptops / 笔记本电脑维修", marcas: ["Dell", "HP", "Asus", "Lenovo", "MacBook"],
      ejemploModelo: "例如：HP Pavilion 15 / MacBook Air 2017",
      ejemploFalla: "例如：不开机、不充电、黑屏、过热、键盘故障、运行慢等",
      casos: [
        { titulo: "电脑不开机", valor: "Laptop no enciende / 电脑不开机", texto: "检查电源输入、充电电路和初级供电。" },
        { titulo: "电脑无显示", valor: "Laptop sin video / 电脑无显示", texto: "检测内存、BIOS、屏幕、屏线和显卡。" },
        { titulo: "过热", valor: "Sobrecalentamiento / 过热", texto: "预防性保养、清洁和更换导热硅脂。" }
      ]
    },
    impresoras: {
      nombre: "Impresoras / 打印机维修", marcas: ["Epson", "HP", "Canon"],
      ejemploModelo: "例如：Epson L3250 / Canon G2110",
      ejemploFalla: "例如：不打印黑色、有线条、无法识别墨盒、废墨垫错误、不开机等",
      casos: [
        { titulo: "更换打印头", valor: "Cambio de cabezal / 更换打印头", texto: "为有线条或缺色的打印机更换并测试打印头。" },
        { titulo: "深度清洁", valor: "Limpieza profunda / 深度清洁", texto: "内部清洁、清洁单元、供墨系统和保养。" },
        { titulo: "废墨垫错误", valor: "Error de almohadillas / 废墨垫错误", texto: "爱普生打印机的检测、保养和清零。" }
      ]
    },
    bocinas: {
      nombre: "Bocinas Bose / Bose 音箱维修", marcas: ["Bose"],
      ejemploModelo: "例如：Bose SoundLink Flex / Bose S1 Pro",
      ejemploFalla: "例如：不充电、不开机、声音失真、蓝牙不稳定、无声音等",
      casos: [
        { titulo: "音箱不充电", valor: "Bocina no carga / 音箱不充电", texto: "检查电池、充电接口和供电电路。" },
        { titulo: "声音失真", valor: "Audio distorsionado / 声音失真", texto: "检测喇叭单元、功放和内部系统。" },
        { titulo: "蓝牙不稳定", valor: "Bluetooth inestable / 蓝牙不稳定", texto: "检查蓝牙模块及其供电。" }
      ]
    }
  }
};
