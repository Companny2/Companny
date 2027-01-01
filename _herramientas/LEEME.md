# Herramientas del sitio

Esta carpeta no forma parte del sitio.

| Comando | Para qué sirve |
|---|---|
| `python3 _herramientas/generar.py` | Vuelve a crear las fichas de producto en inglés, chino y japonés, las páginas de la tienda por categoría, las de contacto y el sitemap |
| `python3 _herramientas/revisar.py` | Busca textos sin traducir, claves faltantes, enlaces rotos y errores de SEO: títulos y descripciones repetidos, páginas huérfanas, canonical, hreflang, alt y sitemap |
| `node _herramientas/pruebas.js` | Recorre el sitio como un cliente en los cuatro idiomas (necesita Playwright). No envía mensajes |

## Agregar o cambiar un producto

1. Edita `productos.json` y la ficha en español (`producto/CODIGO.html`), como hasta ahora. El generador no crea la ficha en español ni toca `feed.xml`.
2. Agrega el nombre del producto, con el mismo código, en `en/productos.json`, `zh/productos.json` y `ja/productos.json`.
3. Ejecuta `generar.py` y `revisar.py`. Si falta un nombre, se usa el español y el programa lo avisa como traducción pendiente.
4. Si cambian los nombres, sube el número de `productos.json?v=` en `tienda.js`.

## Textos de la tienda por categoría

Están en `catalogo.py`, con título, descripción e introducción propios en cada idioma. No se traducen palabra por palabra: cada idioma usa las palabras que busca su público.

Las guías `cambio-de-pantalla-de-laptop`, `laptop-no-enciende`, `laptop-no-carga` y `mantenimiento-de-laptop` existen solo en español. Su menú de idiomas lleva a la página de laptops de cada idioma.
