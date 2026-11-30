# Plan: una página por producto en kahome.com.mx

> Para el agente que trabaje en esta carpeta (`kahome-landing`, repo `kahome-web`). Lo pidió Raúl el 29 nov 2026.
> Aprobado por Raúl: tarea **t148** de la oficina. La propuesta de fondo está en `kahome-oficina/web/2026-11-29-propuesta-paginas-por-producto.md`.
> Responde y escribe en español de México.

## Objetivo

Crear tres páginas propias, una por producto, **sin quitar la portada**. La portada sigue siendo la página principal y desde ella se enlaza a cada producto:

| Orden | URL | H1 |
|---|---|---|
| 1 | `https://kahome.com.mx/persianas/` | Persianas a la medida en Mérida |
| 2 | `https://kahome.com.mx/cortinas/` | Cortinas a la medida en Mérida |
| 3 | `https://kahome.com.mx/papel-tapiz/` | Papel tapiz con instalación en Mérida |

**Por qué:** Google posiciona páginas, no sitios. Hoy una sola página compite por las tres búsquedas y pierde contra páginas de un solo tema. Google Ads también cobra menos cuando el anuncio lleva a una página del mismo tema. Lo que hoy se ve al hacer clic en cada producto se arma con JavaScript (`#productDetail` en `script2.js`), y Google lo lee a medias.

**Fuera de alcance:** lambrín, muro de TV, pisos, deck y follaje. No llevan página por ahora (decisión de Karla y Raúl: no se anuncian hasta tener costos nuevos). Su tarjeta en la portada se queda como está.

## Reglas que no se rompen

- **Sin precios** en ninguna página, texto, schema ni pregunta frecuente. El precio se da por WhatsApp después de recibir fotos y medidas.
- **No inventar cifras:** ni años, ni número de obras, ni garantías. Si falta un dato, deja `<!-- PENDIENTE: ... -->` y anótalo en la lista final.
- **Zona: solo Mérida.** No se anuncian Progreso, Conkal, Chicxulub ni otros municipios.
- **Tono:** estilo de revista de interiorismo, directo, con espacios concretos (recámara, sala, oficina, ventanal). Nada de «tienda barata» ni emojis.
- **No nombrar clientes.** En las fotos de obra se pone solo la colonia.
- **No se publica nada.** Trabaja en una rama (`feat/paginas-por-producto`) y deja el resultado para que Raúl lo revise. No hagas merge a `main` ni despliegues.

## Estructura técnica

1. **Una carpeta por página:** `persianas/index.html`, `cortinas/index.html`, `papel-tapiz/index.html`. El sitio es estático, sin build: no metas frameworks ni dependencias.
2. **Rutas:** dentro de las páginas nuevas, usa rutas desde la raíz (`/styles.css`, `/assets/...`, `/origen.js`) para que funcionen desde una subcarpeta. Revisa que los archivos compartidos (`styles.css`, `v2.css`, `tracking.css`, `tracking.js`, `origen.js`, `script2.js` o lo que haga falta) carguen bien.
3. **Encabezado y pie iguales a la portada:** el mismo menú, con los enlaces a las secciones de la portada como `/#contacto` y `/#faq`. En el menú, «Productos» abre o enlaza a las tres páginas.
4. **`<head>` propio en cada página:**
   - `<title>` único (por ejemplo, «Persianas a la medida en Mérida | Kahome Decoración»);
   - `meta description` única;
   - `canonical` a su propia URL;
   - Open Graph con una foto del producto.
5. **Schema JSON-LD en cada página:**
   - `Service` (tipo de servicio, `provider` = el negocio de la portada, `areaServed` = Mérida, sin `offers` ni precios);
   - `FAQPage` con las preguntas de la página;
   - `BreadcrumbList` (Inicio › Persianas).
6. **Cookies, pixel y origen:** igual que la portada. Que `tracking.js` y el aviso de cookies funcionen igual y que `origen.js` siga detectando de dónde llega el visitante (UTM, gclid, fbclid) en las páginas nuevas.
7. **Mensaje de WhatsApp por página:** el botón y el formulario arman un mensaje que dice el producto, por ejemplo «¡Hola Kahome! Vi su anuncio en Google. Me interesan persianas…». Reutiliza la lógica de `origen.js` y no la dupliques. Si el formulario de 4 pasos de la portada se puede reutilizar con el producto ya marcado, mejor; si no, basta un botón de WhatsApp con mensaje propio y un enlace a `/#contacto`.
8. **`sitemap.xml`:** agrega las tres URL con `lastmod` del día.
9. **`_redirects`:** no ocultes las carpetas nuevas. Agrega este `PLAN-*.md` a la lista de archivos internos que redirigen a `/`, igual que `README.md` y `BACKLOG.md`.
10. **Portada (`index.html`):** cada tarjeta de producto de cortinas, persianas y papel tapiz lleva un enlace visible, del tipo «Ver persianas →», a su página. Lo que se abre con el clic (`#productDetail`) puede quedarse. **No cambies el H1, el formulario ni el resto de la portada.**
11. **Pruebas:** corre las de `tests/` (`origen.test.cjs`, `tracking.test.cjs`) y agrega pruebas si cambias `origen.js`.

## Contenido de cada página (la misma plantilla para las tres)

1. **Inicio:** H1, una línea de lo que resuelve, foto real de obra y botón de WhatsApp.
2. **Para qué espacio:** recámara, sala, oficina o ventanal, cada uno con foto y 1 o 2 líneas.
3. **Tipos:**
   - persianas: blackout, screen y sheer elegance;
   - cortinas: blackout, sheer o visillo y ondulada;
   - papel tapiz: los estilos que haya.

   Toma la tabla comparativa de la portada y adáptala al calor y al sol de Yucatán.
4. **Cómo trabajamos:** asesoría → muestras → medición → cotización → instalación. Se aparta la fecha con anticipo; no pongas porcentajes.
5. **Obras en Mérida:** galería de 3 a 6 fotos con la colonia. Usa las de `assets/`; donde falte foto, deja `<!-- PENDIENTE: foto de ... -->` y no pongas fotos de stock como si fueran obras.
6. **Preguntas frecuentes del producto:** de 5 a 8, sin precios. Por ejemplo:
   - tiempo de entrega;
   - mantenimiento y limpieza;
   - si sirve para baño o para un ventanal con sol directo;
   - motorización;
   - si se puede ver una muestra antes.

   Si la respuesta depende de un dato que no tienes, deja `PENDIENTE`.
7. **Cierre:** botón de WhatsApp, enlaces a las otras dos páginas y a la portada.

**Fotos que ya hay en `assets/`:**
- **Persianas:** `obra-ventanal-jardin-persiana.jpg` y `persianas-enrollables-blackout-oficina.jpeg`.
- **Cortinas:** `obra-sala-cortina-ondulada.jpg`, `cortinas-blackout-sheer-recamara.jpeg`, `cortinas-sheer-visillo-sala.jpeg` y `cortinas-tradicionales-hero.jpg`.
- **Papel tapiz:** solo `papel-tapiz-espiga-sala.jpg`. Raúl va a conseguir más.

## Orden de trabajo

1. Lee el `README.md`, el `BACKLOG.md` (la línea de páginas por producto de julio queda reemplazada por este plan, con URL cortas sin «-merida»), el `TRACKING.md`, `index.html`, `script2.js` y `origen.js`.
2. Haz **solo `/persianas/`** completa y sirve la carpeta (`npx serve .`) para revisarla en el celular y en la computadora. **Para ahí y pide a Raúl que la revise** antes de copiar la plantilla.
3. Con su visto bueno, haz `/cortinas/` y `/papel-tapiz/`. En papel tapiz, deja las fotos que falten marcadas como `PENDIENTE`.
4. Al final: enlaces desde la portada, `sitemap.xml` y `_redirects`, pruebas, y actualiza el `README.md` y el `BACKLOG.md`.

## Cómo se da por terminado

- [ ] Las 3 páginas abren en `/persianas/`, `/cortinas/` y `/papel-tapiz/`, con estilos, fotos y menú, en el celular y en la computadora.
- [ ] Cada una tiene su title, description, canonical, un solo H1, schema válido (probar en validator.schema.org o la prueba de resultados enriquecidos de Google) y nada de precios.
- [ ] El botón de WhatsApp de cada página dice el producto y el origen. Prueba con `?utm_source=google&utm_medium=cpc` y con `?gclid=prueba`.
- [ ] El aviso de cookies y el pixel funcionan igual que en la portada.
- [ ] La portada enlaza a las 3 y todo lo demás sigue igual.
- [ ] `sitemap.xml` está actualizado y las pruebas de `tests/` pasan.
- [ ] Al final, una lista corta para Raúl: qué quedó `PENDIENTE` (fotos y datos), qué hay que hacer después de publicar (enviar el sitemap en Search Console y cambiar la URL final de cada grupo de Google Ads a su página) y cómo verlo localmente.

## Después de publicar (lo hace Raúl, no el agente)

- En Search Console: enviar el sitemap y pedir la indexación de las 3 URL.
- En Google Ads: cambiar la URL final de cada grupo a su página, con los mismos parámetros UTM. Hacerlo de martes a jueves temprano y anotar la fecha. Si las páginas quedan después del 9 de diciembre, esperar a enero.
- Revisar en Search Console a las 4 y a las 8 semanas qué búsquedas traen a cada página.
