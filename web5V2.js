document.addEventListener('DOMContentLoaded', () => {
  const tarjetas = document.querySelectorAll('.equipo-card');

  const panelServicio = document.getElementById('panelServicio');
  const panelDefault = document.getElementById('panelDefault');
  const panelDetalle = document.getElementById('panelDetalle');

  const casosReales = document.getElementById('casosReales');

  const marcaEquipo = document.getElementById('marcaEquipo');
  const modeloEquipo = document.getElementById('modeloEquipo');
  const fallaEquipo = document.getElementById('fallaEquipo');

  const btnWhatsapp = document.getElementById('btnWhatsapp');
  const btnVolver = document.getElementById('btnVolver');

  const telefonoWhatsApp = '50760322222';

  let equipoActivo = '';
  let claveActiva = '';

  const errorMarca = document.getElementById('errorMarca');
  const errorFalla = document.getElementById('errorFalla');
  const formEstado = document.getElementById('formEstado');

  // Español de referencia. servicios.js de cada idioma (en/, zh/, ja/) define PR_IDIOMA con sus textos.
  const I18N = window.PR_I18N;
  const IDIOMA = window.PR_IDIOMA || {};
  const RAIZ = I18N.raiz;
  const T = I18N.completar({
    marca: 'Selecciona una marca', usar: 'Usar en mi mensaje →',
    modelo: 'Ejemplo: marca y modelo del equipo', falla: 'Describe brevemente la falla que presenta',
    enviado: 'Abrimos WhatsApp con tu mensaje. Revísalo y presiona enviar.', abrir: 'Si no se abrió, toca aquí.',
    // Una descripción por foto, de galeria-04.jpg a galeria-23.jpg
    fotos: ["Mesa del taller con tarjetas electrónicas y piezas de equipos desarmados", "Bisagra de laptop sujeta con pinzas frente a una laptop abierta", "Sistema de tinta de una impresora con mangueras de colores", "Impresora Canon abierta junto a una laptop y jeringas de tinta", "Bocina portátil Sony desarmada con su batería", "Base de sonido Bose abierta con su tarjeta electrónica", "Impresora Brother multifunción desarmada durante una revisión", "Entrada del local de PanaRepara en el Centro Comercial El Dorado", "Pasillo del Nivel Amarillo del Centro Comercial El Dorado", "Entrada al Edificio Norte del Centro Comercial El Dorado", "Pasillo interior del Edificio Norte camino al local", "Letrero amarillo de Edificio Norte, Nivel 1", "MacBook Pro encendida sobre la mesa del taller", "Impresora Canon con una hoja de prueba de colores", "Caja para TV con Android en el mostrador", "Anuncio de diagnóstico avanzado con una laptop y su tarjeta madre", "Impresora Epson con páginas de prueba de color", "Fire TV Stick 4K Max en su caja", "Roku Streaming Stick HD en su caja", "Roku Express 4K+ en su caja"],
    fotoAlt: 'Trabajo de reparación realizado en PanaRepara', verFoto: 'Ver foto ',
    mensaje: d => 'Hola, PanaRepara.\n\n' +
      `Servicio seleccionado: ${d.equipo || 'No especificado'}\n` +
      `Marca: ${d.marca || 'No especificada'}\n` +
      `Modelo: ${d.modelo || 'No especificado'}\n` +
      `Resumen de la falla: ${d.falla || 'No indicó la falla'}\n\n` +
      'Quisiera más información y una cotización.'
  }, IDIOMA.textos, 'textos');

  const dataServicios = I18N.completar({
    televisores: {
      nombre: 'Televisores',
      marcas: ['Samsung', 'LG'],
      ejemploModelo: 'Ejemplo: Samsung UN55TU7000 / LG 50UP7750',
      ejemploFalla: 'Ejemplo: no da imagen, pantalla oscura, no enciende, líneas en la pantalla, sin sonido, etc.',
      casos: [
        { titulo: 'TV sin imagen', texto: 'Revisión de retroiluminación, tiras LED, driver y fuente de poder.' },
        { titulo: 'TV no enciende', texto: 'Diagnóstico de standby, fusibles, fuente primaria y componentes dañados.' },
        { titulo: 'TV con sonido pero sin video', texto: 'Pruebas en panel, T-CON, backlight y tarjeta principal.' }
      ]
    },

    /* SERVICIO SUSPENDIDO (2026-06-19): Videojuegos. Para reactivar, descomentar este bloque
       y la tarjeta correspondiente en index.html.
    videojuegos: {
      nombre: 'Video Juegos',
      titulo: 'Reparación de consolas en El Dorado, Ciudad de Panamá',
      descripcion: 'Servicio técnico para PlayStation, Xbox y Nintendo con fallas de HDMI, sobrecalentamiento, encendido, almacenamiento y mantenimiento interno.',
      marcas: ['PS5', 'PS4', 'Xbox Series', 'Xbox One', 'Nintendo Switch'],
      casos: [
        { titulo: 'Puerto HDMI dañado', texto: 'Cambio de HDMI en consolas sin señal o con imagen intermitente.' },
        { titulo: 'Consola se apaga', texto: 'Mantenimiento interno, limpieza y revisión térmica.' },
        { titulo: 'Sobrecalentamiento', texto: 'Cambio de pasta térmica y limpieza profunda.' }
      ]
    },
    */

    laptops: {
      nombre: 'Laptops',
      marcas: ['Dell', 'HP', 'Asus', 'Lenovo', 'MacBook'],
      ejemploModelo: 'Ejemplo: HP Pavilion 15 / MacBook Air 2017',
      ejemploFalla: 'Ejemplo: no enciende, no carga, pantalla negra, se sobrecalienta, falla el teclado, lenta, etc.',
      casos: [
        { titulo: 'Laptop no enciende', texto: 'Revisión de entrada DC, circuito de carga y etapas primarias.' },
        { titulo: 'Laptop sin video', texto: 'Diagnóstico de memoria, BIOS, pantalla, flex y video.' },
        { titulo: 'Sobrecalentamiento', texto: 'Mantenimiento preventivo, limpieza y cambio de pasta térmica.' }
      ]
    },

    impresoras: {
      nombre: 'Impresoras',
      marcas: ['Epson', 'HP', 'Canon'],
      ejemploModelo: 'Ejemplo: Epson L3250 / Canon G2110',
      ejemploFalla: 'Ejemplo: no imprime negro, presenta líneas, no reconoce cartuchos, error de almohadillas, no enciende, etc.',
      casos: [
        { titulo: 'Cambio de cabezal', texto: 'Reemplazo y prueba de cabezal en impresoras con líneas o falta de color.' },
        { titulo: 'Limpieza profunda', texto: 'Limpieza interna, estación de servicio, sistema de tinta y mantenimiento.' },
        { titulo: 'Error de almohadillas', texto: 'Diagnóstico, mantenimiento y reseteo en impresoras Epson.' }
      ]
    },

    bocinas: {
      nombre: 'Bocinas Bose',
      marcas: ['Bose'],
      ejemploModelo: 'Ejemplo: Bose SoundLink Flex / Bose S1 Pro',
      ejemploFalla: 'Ejemplo: no carga, no enciende, audio distorsionado, Bluetooth inestable, sin sonido, etc.',
      casos: [
        { titulo: 'Bocina no carga', texto: 'Revisión de batería, puerto de carga y circuito de alimentación.' },
        { titulo: 'Audio distorsionado', texto: 'Diagnóstico de parlantes, amplificación y sistema interno.' },
        { titulo: 'Bluetooth inestable', texto: 'Revisión del módulo Bluetooth y alimentación.' }
      ]
    }
  }, IDIOMA.servicios, 'servicios');

  function mostrarError(campo, aviso, hayError) {
    campo.setAttribute('aria-invalid', hayError ? 'true' : 'false');
    aviso.hidden = !hayError;
  }

  function validar() {
    const sinMarca = !marcaEquipo.value;
    const sinFalla = !fallaEquipo.value.trim();
    mostrarError(marcaEquipo, errorMarca, sinMarca);
    mostrarError(fallaEquipo, errorFalla, sinFalla);
    if (sinMarca) marcaEquipo.focus();
    else if (sinFalla) fallaEquipo.focus();
    return !sinMarca && !sinFalla;
  }

  function limpiarAvisos() {
    mostrarError(marcaEquipo, errorMarca, false);
    mostrarError(fallaEquipo, errorFalla, false);
    formEstado.textContent = '';
  }

  function limpiarFormulario() {
    limpiarAvisos();
    marcaEquipo.value = '';
    modeloEquipo.value = '';
    fallaEquipo.value = '';
  }

  function cargarMarcas(marcas) {
    marcaEquipo.innerHTML = '<option value="">' + T.marca + '</option>';

    marcas.forEach(marca => {
      const option = document.createElement('option');
      option.value = marca;
      option.textContent = marca;
      marcaEquipo.appendChild(option);
    });
    if (marcas.length === 1) marcaEquipo.value = marcas[0]; // una sola marca: queda elegida
  }

  function cargarCasos(casos) {
    casosReales.innerHTML = '';

    casos.forEach(caso => {
      const card = document.createElement('button');
      card.type = 'button';
      card.className = 'caso-card';
      card.innerHTML = `
        <h4>${caso.titulo}</h4>
        <p>${caso.texto}</p>
        <span class="caso-usar">${T.usar}</span>
      `;
      card.addEventListener('click', () => usarCaso(caso));
      casosReales.appendChild(card);
    });
  }

  function usarCaso(caso) {
    // Precarga el caso en el resumen de la falla para enviarlo sin escribir
    fallaEquipo.value = caso.valor || caso.titulo; // valor: texto que también entiende el taller
    mostrarError(fallaEquipo, errorFalla, false);

    const y = panelServicio.getBoundingClientRect().top + window.pageYOffset - 95;
    window.scrollTo({ top: y });

    fallaEquipo.classList.add('campo-resaltado');
    setTimeout(() => fallaEquipo.classList.remove('campo-resaltado'), 1400);
  }

  function activarSoloUnaTarjeta(tarjetaActiva) {
    tarjetas.forEach(tarjeta => {
      tarjeta.classList.remove('activo');

      if (tarjeta === tarjetaActiva) {
        tarjeta.classList.add('activo');
      } else {
        tarjeta.classList.add('oculto');
      }
    });
  }

  function mostrarTodasLasTarjetas() {
    tarjetas.forEach(tarjeta => {
      tarjeta.classList.remove('activo');
      tarjeta.classList.remove('oculto');
    });
  }

  function abrirDetalle(clave, tarjeta, desplazar = true) {
    const servicio = dataServicios[clave];
    if (!servicio) return;

    equipoActivo = servicio.nombre;

    claveActiva = clave;
    limpiarFormulario();
    cargarMarcas(servicio.marcas);
    cargarCasos(servicio.casos);

    // Ejemplos del formulario según el equipo seleccionado
    modeloEquipo.placeholder = servicio.ejemploModelo || T.modelo;
    fallaEquipo.placeholder = servicio.ejemploFalla || T.falla;

    panelDefault.classList.add('hidden');
    panelDetalle.classList.remove('hidden');

    activarSoloUnaTarjeta(tarjeta);

    if (!desplazar) return;

    const y = panelServicio.getBoundingClientRect().top + window.pageYOffset - 95;
    window.scrollTo({ top: y });
  }

  function volverAVistaGeneral() {
    equipoActivo = '';
    claveActiva = '';
    panelDetalle.classList.add('hidden');
    panelDefault.classList.remove('hidden');
    mostrarTodasLasTarjetas();
    limpiarFormulario();

    // Reposiciona la vista en las categorías para que queden centradas/visibles
    const seccion = document.getElementById('servicios');
    if (seccion) {
      const y = seccion.getBoundingClientRect().top + window.pageYOffset - 80;
      window.scrollTo({ top: y });
    }
  }

  tarjetas.forEach(tarjeta => {
    tarjeta.addEventListener('click', () => {
      const clave = tarjeta.dataset.equipo;
      abrirDetalle(clave, tarjeta);
    });
  });

  btnVolver.addEventListener('click', volverAVistaGeneral);

  marcaEquipo.addEventListener('change', () => { if (marcaEquipo.value) mostrarError(marcaEquipo, errorMarca, false); });
  fallaEquipo.addEventListener('input', () => { if (fallaEquipo.value.trim()) mostrarError(fallaEquipo, errorFalla, false); });

  btnWhatsapp.addEventListener('click', () => {
    formEstado.textContent = '';
    if (!validar()) return;
    const mensaje = encodeURIComponent(T.mensaje({
      equipo: equipoActivo,
      marca: marcaEquipo.value,
      modelo: modeloEquipo.value.trim(),
      falla: fallaEquipo.value.trim()
    }));

    // Solo abre WhatsApp con el mensaje escrito: lo envía el cliente
    const url = `https://wa.me/${telefonoWhatsApp}?text=${mensaje}`;
    window.open(url, '_blank', 'noopener');
    const enlace = document.createElement('a');
    enlace.href = url;
    enlace.target = '_blank';
    enlace.rel = 'noopener noreferrer';
    enlace.textContent = T.abrir;
    formEstado.replaceChildren(T.enviado + ' ', enlace);
  });

  // -------------------- Cambio de idioma: conserva lo escrito --------------------
  const buscador = document.getElementById('tiendaBuscar');
  window.PR_ESTADO = {
    leer: () => ({
      equipo: claveActiva, marca: marcaEquipo.value, modelo: modeloEquipo.value, falla: fallaEquipo.value,
      busqueda: buscador ? buscador.value : ''
    })
  };
  try {
    const guardado = JSON.parse(sessionStorage.getItem('pr-cambio-idioma') || 'null');
    sessionStorage.removeItem('pr-cambio-idioma');
    if (guardado) {
      const tarjeta = document.querySelector(`.equipo-card[data-equipo="${guardado.equipo}"]`);
      if (tarjeta) {
        abrirDetalle(guardado.equipo, tarjeta, false);
        marcaEquipo.value = guardado.marca;
        modeloEquipo.value = guardado.modelo;
        fallaEquipo.value = guardado.falla;
      }
      if (buscador && guardado.busqueda) {
        buscador.value = guardado.busqueda;
        buscador.dispatchEvent(new Event('input'));
      }
    }
  } catch (e) { /* sin almacenamiento: la página abre normal */ }

  // -------------------- Carrusel de trabajos --------------------
  const carousel = document.getElementById('galeriaCarousel');

  if (carousel) {
    const totalFotos = parseInt(carousel.dataset.fotos, 10) || 0;
    const dotsWrap = carousel.querySelector('#carouselDots');
    const reducirMovimiento = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // Fotos que NO se muestran en el carrusel (numeración original del archivo)
    const omitir = [1, 2, 3];

    // Construir las fotos del carrusel
    const slides = [];
    for (let i = 1; i <= totalFotos; i++) {
      if (omitir.includes(i)) continue;
      const slide = document.createElement('div');
      slide.className = 'slide' + (slides.length === 0 ? ' active' : '');
      const img = document.createElement('img');
      img.src = RAIZ + 'images/galeria-' + String(i).padStart(2, '0') + '.jpg';
      img.alt = T.fotos[i - 4] || T.fotoAlt;
      img.loading = slides.length < 2 ? 'eager' : 'lazy';
      img.decoding = 'async';
      slide.appendChild(img);
      carousel.insertBefore(slide, carousel.querySelector('.carousel-prev'));
      slides.push(slide);
    }

    let actual = 0;
    let timer = null;
    let pausaTimer = null;

    slides.forEach((_, i) => {
      const dot = document.createElement('button');
      dot.type = 'button';
      dot.setAttribute('aria-label', T.verFoto + (i + 1));
      dot.addEventListener('click', () => { mostrar(i); pausarTrasInteraccion(); });
      dotsWrap.appendChild(dot);
    });
    const dots = [...dotsWrap.children];

    function mostrar(i) {
      actual = (i + slides.length) % slides.length;
      slides.forEach((s, idx) => {
        s.classList.toggle('active', idx === actual);
        s.setAttribute('aria-hidden', idx !== actual); // el lector de pantalla solo lee la foto visible
      });
      dots.forEach((d, idx) => d.classList.toggle('active', idx === actual));
    }

    function siguiente() { mostrar(actual + 1); }

    function detener() { clearInterval(timer); timer = null; }

    function iniciar() {
      detener();
      clearTimeout(pausaTimer);
      pausaTimer = null;
      if (reducirMovimiento) return;
      timer = setInterval(siguiente, 3500);
    }

    // Tras una interacción manual: detener y reanudar el giro 10 s después
    function pausarTrasInteraccion() {
      detener();
      clearTimeout(pausaTimer);
      pausaTimer = setTimeout(iniciar, 10000);
    }

    mostrar(0);
    iniciar();

    carousel.querySelector('.carousel-next').addEventListener('click', () => { siguiente(); pausarTrasInteraccion(); });
    carousel.querySelector('.carousel-prev').addEventListener('click', () => { mostrar(actual - 1); pausarTrasInteraccion(); });

    carousel.addEventListener('mouseenter', detener);
    carousel.addEventListener('focusin', detener);
    carousel.addEventListener('focusout', () => { if (!pausaTimer) iniciar(); });
    // Al salir el cursor solo reanuda si no hay una pausa manual de 10 s en curso
    carousel.addEventListener('mouseleave', () => { if (!pausaTimer) iniciar(); });
  }

  /* -------------------- DISTINTIVOS: solo visibles arriba -------------------- */
  const topBadges = document.querySelector('.top-badges');
  if (topBadges) {
    const UMBRAL = 80; // px de scroll a partir de los cuales se ocultan
    let ticking = false;
    const actualizar = () => {
      topBadges.classList.toggle('oculto', window.scrollY > UMBRAL);
      ticking = false;
    };
    window.addEventListener('scroll', () => {
      if (!ticking) { ticking = true; requestAnimationFrame(actualizar); }
    }, { passive: true });
    actualizar(); // estado inicial
  }
});
