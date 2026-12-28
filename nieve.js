/* Nieve de fondo. Para quitarla, borra la línea <script src="nieve.js..."> del index.html */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  function crearNieve(destino, estilo) {
    const lienzo = document.createElement('canvas');
    const ctx = lienzo.getContext('2d');
    if (!ctx) return;
    lienzo.setAttribute('aria-hidden', 'true');
    lienzo.style.cssText = 'top:0;left:0;width:100%;height:100%;pointer-events:none;' + estilo;
    destino.prepend(lienzo);

    let ancho = 0, alto = 0, copos = [], cuadro = 0, antes = 0;

    // z = cercanía: los copos cercanos son más grandes, rápidos y visibles
    const nuevo = () => {
      const z = Math.random();
      return {
        x: Math.random() * ancho, y: Math.random() * alto,
        r: 0.8 + z * 2.2, vel: 18 + z * 42, alfa: 0.3 + z * 0.5,
        fase: Math.random() * 6.28, vaiven: 6 + Math.random() * 14
      };
    };

    function medir() {
      const w = lienzo.clientWidth, h = lienzo.clientHeight;
      if (!w || !h || (w === ancho && h === alto)) return;
      const dpr = Math.min(devicePixelRatio || 1, 2);
      // Conserva los copos al cambiar el tamaño (la barra del navegador móvil lo hace al bajar)
      copos.forEach(c => { c.x *= w / ancho; c.y *= h / alto; });
      ancho = w; alto = h;
      lienzo.width = w * dpr; lienzo.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = '#fff';
      const total = Math.min(160, Math.max(30, Math.round(w * h / 9000)));
      while (copos.length < total) copos.push(nuevo());
      copos.length = total;
    }

    function dibujar(t) {
      const dt = Math.min((t - antes) / 1000, 0.05);
      antes = t;
      ctx.clearRect(0, 0, ancho, alto);
      for (const c of copos) {
        c.y += c.vel * dt;
        if (c.y > alto + 5) { c.y = -5; c.x = Math.random() * ancho; }
        ctx.globalAlpha = c.alfa;
        ctx.beginPath();
        ctx.arc(c.x + Math.sin(t / 1600 + c.fase) * c.vaiven, c.y, c.r, 0, 6.29);
        ctx.fill();
      }
      cuadro = requestAnimationFrame(dibujar);
    }

    medir();
    new ResizeObserver(medir).observe(lienzo);
    // Solo se anima mientras está en pantalla
    new IntersectionObserver(([e]) => {
      cancelAnimationFrame(cuadro);
      if (e.isIntersecting) { antes = performance.now(); cuadro = requestAnimationFrame(dibujar); }
    }).observe(lienzo);
  }

  crearNieve(document.body, 'position:fixed;z-index:-1;');
  // La portada tiene foto propia y taparía la nieve general
  document.querySelectorAll('.hero').forEach(s => crearNieve(s, 'position:absolute;'));
})();
