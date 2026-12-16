# Villa Ejemplo — datos de demostración

**Villa Ejemplo no existe.** Es un municipio ficticio. Todas las ordenanzas,
plazos, tasas y oficinas de esta carpeta fueron redactados para demostrar y
probar MentorIA GovDesk; no reproducen ni resumen normativa real de ningún
país o municipio y no deben usarse como orientación legal.

Para adaptar GovDesk a un municipio real, copie esta carpeta y reemplace:

- `municipality.json` — nombre, prefijo de expedientes y canal de atención humana.
- `normativa/*.md` — un archivo por norma, con un encabezado `## Artículo N. Título` por artículo.
- `procedures.json` — los trámites que el agente puede iniciar y los datos que debe pedir.

Luego ejecute `govdesk --data ruta/a/su/carpeta chat`.
