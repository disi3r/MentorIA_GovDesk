# MentorIA GovDesk

*Un asistente de código abierto que explica los trámites municipales citando la norma, y que solo presenta solicitudes con la confirmación del ciudadano y la revisión de un servidor público.*

[Read in English](README.md)

## Estado

**Alfa.** El código de este repositorio funciona, tiene pruebas e incluye un municipio *ficticio* para probarlo. **Todavía no se ha desplegado en un municipio real.** El primer piloto es el siguiente hito de la [hoja de ruta](roadmap/milestones.md).

## Qué hace hoy

- **Responde citando el artículo.** La normativa se indexa artículo por artículo y cada respuesta indica de cuál proviene.
- **Se abstiene cuando debe.** Si ninguna norma cubre la pregunta, lo dice y deriva a una persona en lugar de improvisar.
- **Guía el trámite paso a paso.** Pide los datos, los valida, muestra un resumen y solo envía tras un «sí» explícito.
- **Mantiene a una persona en el circuito.** Todo lo que presenta nace como *pendiente de revisión humana*.
- **Deja rastro auditable.** Cada paso queda en una bitácora encadenada por hash, sin datos personales; `govdesk audit-verify` detecta alteraciones.
- **Mide la fricción.** `govdesk stats` muestra qué preguntas no tienen base normativa y en qué campo del formulario abandona la gente.
- **Funciona sin conexión y sin dependencias.** Por defecto cita los artículos textualmente. El modelo de lenguaje es opcional y solo redacta; su respuesta se descarta si no cita los artículos recuperados.

## Inicio rápido

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/disi3r/MentorIA_GovDesk.git
cd MentorIA_GovDesk
pip install -e .
govdesk chat
```

```bash
govdesk serve                    # página de chat y API en http://127.0.0.1:8000
govdesk eval evals/golden.json   # calidad de búsqueda y de abstención
```

El municipio de demostración, **Villa Ejemplo, no existe**; sus ordenanzas se redactaron para este proyecto y no son orientación legal.

## Adaptarlo a un municipio real

Un municipio es una carpeta de archivos de texto; no hay que tocar código. Copie [`src/govdesk/sample_data/villa_ejemplo`](src/govdesk/sample_data/villa_ejemplo), reemplace la normativa y los trámites, y ejecute `govdesk --data ruta/a/la/carpeta chat`. Vea la [guía de pilotos](public-sector-integration/pilot_guidelines.md).

## Participar

Se aceptan issues y pull requests en español o inglés. Lea [CONTRIBUTING.md](CONTRIBUTING.md). Los reportes de seguridad van por [SECURITY.md](SECURITY.md).

## Acerca de

MentorIA GovDesk es una iniciativa de [IDECON 3x7](https://idecon.org) (Ideas Constitucionales). Licencia [Apache 2.0](LICENSE).
