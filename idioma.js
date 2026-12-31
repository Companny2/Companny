/* Menú de idiomas: se cierra al tocar fuera o con Escape */
(() => {
  const menu = document.querySelector('.idioma');
  if (!menu) return;
  document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
  });
})();
