/* Traducciones de los formularios y la tienda.
   PR_I18N.completar(es, propio, zona) devuelve los textos del idioma de la página. Si falta alguno usa el
   español para no dejar un hueco, y lo anota en PR_I18N.pendientes y en la consola: nunca lo oculta. */
window.PR_I18N = (() => {
  const idioma = document.documentElement.lang || 'es';
  const esEspanol = /^es\b/i.test(idioma);
  const pendientes = [];

  function pendiente(clave) {
    if (pendientes.includes(clave)) return;
    pendientes.push(clave);
    console.warn('[i18n] Traducción pendiente (' + idioma + '): ' + clave);
  }

  function completar(es, propio, zona) {
    if (esEspanol) return es;
    if (propio === undefined || propio === null || propio === '') { pendiente(zona); return es; }
    if (Array.isArray(es) && es.length && typeof es[0] === 'object')
      return es.map((v, i) => completar(v, propio[i], zona + '[' + i + ']'));
    if (typeof es === 'object' && !Array.isArray(es)) {
      const r = Object.assign({}, propio);
      for (const k in es) r[k] = completar(es[k], propio[k], zona + '.' + k);
      return r;
    }
    return propio;
  }

  return { idioma, esEspanol, raiz: esEspanol ? '' : '../', pendientes, pendiente, completar };
})();
