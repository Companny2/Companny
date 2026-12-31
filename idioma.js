/* Menú de idiomas: se cierra al tocar fuera o con Escape, y al cambiar de idioma
   conserva la sección que se está viendo y lo escrito en el formulario o el buscador. */
(() => {
  const menu = document.querySelector('.idioma');
  if (!menu) return;
  const CLAVE = 'pr-cambio-idioma';
  document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
  });

  // Última sección con id que ya pasó bajo el encabezado
  function seccionVisible() {
    const encabezado = document.querySelector('.header');
    const limite = (encabezado ? encabezado.offsetHeight : 0) + 60;
    let id = '';
    document.querySelectorAll('main section[id]').forEach(s => {
      if (s.getBoundingClientRect().top < limite) id = s.id;
    });
    return id;
  }

  menu.querySelectorAll('.idioma-lista a').forEach(a => a.addEventListener('click', () => {
    const id = seccionVisible();
    a.hash = id && id !== 'inicio' ? id : '';
    try {
      const estado = window.PR_ESTADO ? window.PR_ESTADO.leer() : null;
      if (estado) sessionStorage.setItem(CLAVE, JSON.stringify(estado));
    } catch (e) { /* sin almacenamiento: solo se pierde lo escrito */ }
  }));
})();
