# Catálogo FFS 2027

Visor estático de las páginas originales del catálogo (actualmente 92): animación de libro con StPageFlip, arrastre, botones, flechas del teclado, botón **Cover** (o tecla Inicio) para volver a la portada, doble página en escritorio y página individual en móvil. No requiere frameworks, npm ni servidor de aplicación.

## Ejecutar localmente

Se necesita Python 3:

```sh
python3 scripts/build.py
python3 -m http.server 8000 --directory _site
```

Abrir http://localhost:8000. Usar un servidor HTTP; abrir el HTML directamente con `file://` no permite leer el manifiesto JSON.

## Agregar o actualizar páginas

Colocar o reemplazar los PNG en `img/` con nombres que terminen en el número de página:

```text
Cat_FFS_2027_V11_Página_01.png
Cat_FFS_2027_V11_Página_02.png
...
Cat_FFS_2027_V11_Página_92.png
```

El nombre antes del número puede cambiar entre exportaciones (por ejemplo `V4` → `V5`), pero todas las imágenes de `img/` deben venir de la misma exportación: al actualizar, borrar primero las imágenes anteriores. `scripts/check.py` falla si se mezclan nombres distintos o si un PNG no termina en número.

No modificar HTML ni JavaScript ni mantener un número de páginas manualmente. El generador descubre las imágenes en orden numérico y conserva su nombre Unicode exacto, tanto si la tilde viene compuesta como descompuesta desde macOS. La numeración debe comenzar en 01, sin huecos ni duplicados. Mantener la misma proporción de página. El contenido del catálogo procede únicamente de los PNG originales.

En local, repetir `python3 scripts/build.py` después de cambiar imágenes. Al subir los cambios a `main`, GitHub Actions genera automáticamente `pages.json` y publica el sitio actualizado. `pages.json` es generado, no se edita a mano. `_site/` es descartable y no se versiona.

```sh
python3 scripts/check.py
python3 scripts/build.py
git add img pages.json
git commit -m "Actualizar páginas del catálogo"
git push origin main
```

## PDF descargable

El botón **Download PDF** descarga el único archivo `.pdf` de la raíz del proyecto. El generador lo publica siempre como `FFS_Catalog_2027.pdf`, así que para actualizarlo basta reemplazar el PDF (puede tener otro nombre) y hacer push; no hay que tocar el HTML. `scripts/check.py` falla si no hay PDF o si hay más de uno.

## GitHub Pages

Repositorio: https://github.com/domensan/Catalogue_Online_FFS

URL prevista: https://domensan.github.io/Catalogue_Online_FFS/

En **Settings → Pages → Build and deployment → Source**, seleccionar **GitHub Actions**. El flujo `.github/workflows/pages.yml` valida las imágenes, genera `_site/` y lo publica en cada push a `main`. También puede ejecutarse manualmente desde **Actions → Publicar catálogo → Run workflow**. El sitio usa rutas relativas para funcionar bajo el subdirectorio del repositorio.

## Carga y accesibilidad

Solo se asigna una URL a la página actual y a un grupo cercano de páginas; las demás no se descargan hasta acercarse a ellas. Las páginas ya cargadas se conservan para poder retroceder. No se modifican ni recomprimen las imágenes originales. La velocidad de descarga de cada página depende del tamaño de su PNG.

Los botones tienen etiquetas accesibles, el contador anuncia la página actual y se respeta la preferencia de movimiento reducido. En una vista doble, el contador señala la primera página visible. El texto dentro de las imágenes no puede ser interpretado por lectores de pantalla; sería necesario proporcionar una transcripción para ofrecer ese contenido de forma accesible.

## Librería

[StPageFlip 2.0.7](https://github.com/Nodlik/StPageFlip), distribuida localmente en `vendor/page-flip.browser.js`, sin dependencias ni CDN en tiempo de ejecución. Licencia MIT incluida en `vendor/StPageFlip-LICENSE`.

## Comentarios compartidos en Google Sheets (desactivados)

El catálogo público abre en la portada. La introducción y los controles de revisión están comentados en `index.html`, y su inicialización en `app.js`. El generador omite esos bloques de HTML y `review.js`. Para reactivar la revisión, recuperar los bloques comentados, sustituir los controles de navegación del catálogo por los comentados y volver a incluir `review.js` en el generador. Las instrucciones siguientes corresponden al modo de revisión.

Pulsa **Review mode**, espera que carguen los comentarios y selecciona un punto de la página. Escribe tu nombre y comentario, y pulsa **Save**. El visor confirma el guardado solo cuando Apps Script responde correctamente. **Refresh comments** recupera las notas de otros revisores. No hay actualización en tiempo real.

Los comentarios se guardan en la pestaña **Comments** de la planilla privada del propietario. Cualquier visitante del catálogo puede leerlos y agregar notas; los nombres son declarados, no verificados. Las notas publicadas son de solo lectura, salvo **Delete comment**, disponible únicamente en el navegador que creó la nota. La propiedad se verifica con una clave aleatoria de 256 bits guardada localmente; el servidor conserva solo su hash SHA-256 en la columna **Owner hash**, que nunca devuelve al catálogo. Borrar el almacenamiento del navegador pierde esa capacidad: el propietario de la planilla todavía puede eliminar la fila manualmente. El nombre no da permiso para borrar. El propietario puede corregirlas, eliminar filas o cambiar **Status** a **Resolved** (resuelto) u **Open** (pendiente) directamente en Sheets. No cambiar los encabezados, los IDs ni los hashes de propiedad. Las posiciones X/Y son proporciones entre 0 y 1.

La planilla es https://docs.google.com/spreadsheets/d/1LMfiDG1WuCj6wvtCitj4_iDcCddZ72R1o2OqZFYkLA4/edit. La URL pública de Apps Script está en `review.js`. El código desplegado se conserva en `apps-script/Code.gs`; este archivo no se incluye en `_site/`. La aplicación web se despliega en Apps Script con **Execute as: Me** y **Who has access: Anyone**. Los cambios al código del servidor requieren actualizar la versión del despliegue en Apps Script; el push a GitHub solo publica el visor.

Si falla el envío, el texto permanece en el diálogo. **Retry save** reenvía el mismo ID y contenido, evitando duplicados si Google ya lo guardó pero la respuesta se perdió. No cerrar la pestaña antes de confirmar el guardado. Las notas de la antigua demo local permanecen en el almacenamiento de su navegador; no se publican automáticamente.

Al terminar la revisión se puede archivar el despliegue de Apps Script y conservar la planilla. El servidor acepta páginas 1–500 (`MAX_PAGE` en `apps-script/Code.gs`); el visor limita los comentarios al número real de páginas. Reemplazar imágenes con otra composición puede cambiar a qué contenido apunta una anotación anterior.

Pruebas: `node scripts/check-apps-script.cjs` valida el servidor con dobles locales; `node scripts/check-review.cjs` prueba el flujo del navegador con respuestas simuladas, sin escribir en Sheets (requiere Playwright y servidor local en 8765).

### Actualizar a eliminación por autor y empezar de cero

1. Reemplazar el contenido de Code.gs en Apps Script por `apps-script/Code.gs` y guardar.
2. Ejecutar **resetComments** desde el editor: agrega la columna Owner hash y borra TODOS los comentarios existentes, conservando encabezados y otras pestañas. Esta función no está expuesta en el servicio público. No volver a ejecutarla salvo que se quiera vaciar nuevamente la revisión.
3. En **Deploy → Manage deployments**, editar el despliegue actual y seleccionar **New version → Deploy**. Conservar **Execute as: Me** y **Anyone**. La URL /exec debe seguir siendo la misma.
4. Publicar el visor actualizado tras verificar que el servicio responde con `version: 2`.

**setup** actualiza la estructura sin borrar comentarios. **resetComments** sí los elimina. El botón de borrado solicita confirmación y espera la respuesta del servidor antes de retirar el marcador. Reintentar un borrado no afecta otras filas.
