/* Textos en inglés del formulario de servicios. Los usa web5V2.js en /en/. */
window.PR_IDIOMA = {
  textos: {
    marca: 'Select a brand', usar: 'Use in my message →',
    modelo: 'Example: brand and model of your device', falla: 'Briefly describe the problem',
    enviado: 'WhatsApp is open with your message. Review it and tap send.', abrir: 'Did not open? Tap here.',
    // Una descripción por foto, de galeria-04.jpg a galeria-23.jpg
    fotos: ["Workshop table with circuit boards and parts from devices being repaired", "Laptop hinge held with tweezers in front of an open laptop", "Printer ink system with colored tubes", "Open Canon printer next to a laptop and ink syringes", "Sony portable speaker taken apart with its battery", "Bose sound dock opened to show its circuit board", "Brother all-in-one printer taken apart for inspection", "PanaRepara storefront in the El Dorado Mall", "Yellow Level hallway in the El Dorado Mall", "Entrance to the North Building of the El Dorado Mall", "Hallway inside the North Building on the way to the shop", "Yellow sign for the North Building, Level 1", "MacBook Pro turned on at the workshop table", "Canon printer with a color test page", "Android TV box on the counter", "Advanced diagnostics poster showing a laptop and its motherboard", "Epson printer with color test pages", "Fire TV Stick 4K Max in its box", "Roku Streaming Stick HD in its box", "Roku Express 4K+ in its box"],
    fotoAlt: 'Repair job done at PanaRepara in Panama City, Panama', verFoto: 'View photo ',
    mensaje: d => 'Hello PanaRepara.\n\n' +
      `Service: ${d.equipo || 'Not specified'}\n` +
      `Brand: ${d.marca || 'Not specified'}\n` +
      `Model: ${d.modelo || 'Not specified'}\n` +
      `Problem: ${d.falla || 'Not specified'}\n\n` +
      'I would like more information and a quote.\n(English website)'
  },
  tienda: {
    cats: { Todas: 'All', Tintas: 'Ink', Toners: 'Toner', Laptop: 'Laptop', TV: 'TV' },
    error: 'The catalog could not be loaded. Message us on WhatsApp.',
    anterior: 'Previous page', siguiente: 'Next page', pagina: 'Page ',
    info: (p, tp, n) => `Page ${p} of ${tp} · ${n} ${n === 1 ? 'product' : 'products'}`,
    comprar: 'Buy via WhatsApp', moneda: '$',
    msg: (p, precio) => `Hello PanaRepara, I would like to buy:\n${p.nombre}\nCode: ${p.codigo || ''}\nPrice: $${precio}\nIs it available?\n(English website)`
  },
  servicios: {
    televisores: {
      nombre: 'TV repair', marcas: ['Samsung', 'LG'],
      ejemploModelo: 'Example: Samsung UN55TU7000 / LG 50UP7750',
      ejemploFalla: 'Example: no picture, dark screen, will not turn on, lines on the screen, no sound, etc.',
      casos: [
        { titulo: 'TV has no picture', texto: 'We check the backlight, LED strips, driver and power supply.' },
        { titulo: 'TV will not turn on', texto: 'We test standby, fuses, the primary power supply and damaged components.' },
        { titulo: 'TV has sound but no picture', texto: 'We test the panel, T-CON, backlight and main board.' }
      ]
    },
    laptops: {
      nombre: 'Laptop repair', marcas: ['Dell', 'HP', 'Asus', 'Lenovo', 'MacBook'],
      ejemploModelo: 'Example: HP Pavilion 15 / MacBook Air 2017',
      ejemploFalla: 'Example: will not turn on, not charging, black screen, overheating, keyboard problem, slow, etc.',
      casos: [
        { titulo: 'Laptop will not turn on', texto: 'We check the DC input, charging circuit and primary power stages.' },
        { titulo: 'Laptop has no display', texto: 'We test memory, BIOS, screen, display cable and graphics.' },
        { titulo: 'Laptop is overheating', texto: 'Preventive maintenance, cleaning and new thermal paste.' }
      ]
    },
    impresoras: {
      nombre: 'Printer repair', marcas: ['Epson', 'HP', 'Canon'],
      ejemploModelo: 'Example: Epson L3250 / Canon G2110',
      ejemploFalla: 'Example: not printing black, lines on the page, cartridges not recognized, ink pad error, will not turn on, etc.',
      casos: [
        { titulo: 'Print head replacement', texto: 'We replace and test the print head on printers with lines or missing colors.' },
        { titulo: 'Deep cleaning', texto: 'Internal cleaning, service station, ink system and maintenance.' },
        { titulo: 'Ink pad error', texto: 'Diagnosis, maintenance and reset on Epson printers.' }
      ]
    },
    bocinas: {
      nombre: 'Bose speaker repair', marcas: ['Bose'],
      ejemploModelo: 'Example: Bose SoundLink Flex / Bose S1 Pro',
      ejemploFalla: 'Example: not charging, will not turn on, distorted audio, unstable Bluetooth, no sound, etc.',
      casos: [
        { titulo: 'Speaker will not charge', texto: 'We check the battery, charging port and power circuit.' },
        { titulo: 'Distorted audio', texto: 'We test the speaker drivers, amplifier and internal system.' },
        { titulo: 'Unstable Bluetooth', texto: 'We check the Bluetooth module and its power supply.' }
      ]
    }
  }
};
