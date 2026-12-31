/* Imprime en JSON los textos de los formularios y la tienda en los cuatro idiomas (lo usa revisar.py).
   Ejecuta los archivos reales del sitio; el español se obtiene de web5V2.js y tienda.js. */
const fs = require('fs'), path = require('path'), vm = require('vm');
const raiz = path.join(__dirname, '..');
const leer = f => fs.readFileSync(path.join(raiz, f), 'utf8');

const es = {};
const nada = new Proxy(function () {}, { get: (_, k) => (k === Symbol.toPrimitive ? () => '' : k === Symbol.iterator ? function* () {} : nada), apply: () => nada, set: () => true });
const ctx = {
  console, setTimeout: () => 0, setInterval: () => 0, clearInterval() {}, clearTimeout() {}, fetch: () => new Promise(() => {}),
  document: { getElementById: () => nada, querySelectorAll: () => [], querySelector: () => null, addEventListener: (_, f) => f() },
  sessionStorage: { getItem: () => null, removeItem() {} }
};
ctx.window = { matchMedia: () => nada, PR_I18N: { esEspanol: true, raiz: '', completar: (o, _, zona) => (es[zona] = o) } };
vm.createContext(ctx);
vm.runInContext(leer('web5V2.js'), ctx);
vm.runInContext(leer('tienda.js'), ctx);

const todo = { es };
for (const l of ['en', 'zh', 'ja']) {
  const c = { window: {} };
  vm.runInNewContext(leer(l + '/servicios.js'), c);
  todo[l] = c.window.PR_IDIOMA;
}
// Las funciones (mensajes de WhatsApp, contador) se convierten en texto con datos de ejemplo
const d = { equipo: '<equipo>', marca: '<marca>', modelo: '<modelo>', falla: '<falla>' };
const p = { nombre: '<nombre>', original: '<original>', codigo: '<codigo>' };
const datos = { mensaje: [d], info: [1, 2, 9], msg: [p, '0.00'] };
console.log(JSON.stringify(todo, (k, v) => (typeof v === 'function' ? v(...datos[k]) : v)));
