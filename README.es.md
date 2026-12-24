<p align="center">
  <a href="https://disier.tech"><img src="assets/disiertech_logo.png" alt="DisierTECH" width="120"></a>
</p>

<h1 align="center">MentorIA GovDesk</h1>

<p align="center">
  <strong>La puerta de entrada digital e inteligente a los servicios públicos municipales.</strong>
</p>

<p align="center">
  <em>Un asistente de código abierto que explica los trámites municipales citando la norma,<br>
  y que solo presenta solicitudes con la confirmación del ciudadano y la revisión de un servidor público.</em>
</p>

<p align="center">
  <a href="https://github.com/disi3r/MentorIA_GovDesk/actions/workflows/ci.yml"><img src="https://github.com/disi3r/MentorIA_GovDesk/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="#estado"><img src="https://img.shields.io/badge/estado-alfa-orange?style=flat-square" alt="Estado: alfa"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-Apache--2.0-blue?style=flat-square" alt="Licencia: Apache 2.0"></a>
  <a href="https://disier.tech"><img src="https://img.shields.io/badge/liderado%20por-DisierTECH-0b5ed7?style=flat-square" alt="Liderado por DisierTECH"></a>
  <a href="https://idecon.org"><img src="https://img.shields.io/badge/en%20alianza%20con-IDECON%203x7-orange?style=flat-square" alt="En alianza con IDECON 3x7"></a>
</p>

<p align="center">
  Liderado por <a href="https://disier.tech"><strong>DisierTECH</strong></a> · Desarrollador principal: <a href="https://github.com/disi3r"><strong>Daniel Sánchez</strong></a> · En alianza con <a href="https://idecon.org"><strong>IDECON 3x7</strong></a>
</p>

<p align="center">
  <a href="#inicio-rápido">Inicio rápido</a> ·
  <a href="README.md#explore-the-repository">Documentación</a> ·
  <a href="https://mentoria.idecon.org">Prototipo del front-end</a> ·
  <a href="#participar">Participar</a> ·
  <a href="README.md">Read in English</a>
</p>

---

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

## Liderazgo y aliados

**[DisierTECH](https://disier.tech) lidera MentorIA GovDesk.** Tiene a su cargo la dirección del producto, la arquitectura, las versiones y el mantenimiento de este repositorio. El desarrollador y mantenedor principal es **Daniel Sánchez** ([@disi3r](https://github.com/disi3r)).

**[IDECON 3x7](https://idecon.org)** (Ideas Constitucionales) es el aliado institucional del proyecto. Aporta la investigación constitucional y de derecho administrativo que define lo que el asistente puede decir y hacer.

Ambas organizaciones trabajan codo a codo: DisierTECH construye y mantiene la tecnología; IDECON 3x7 la fundamenta en derechos (petición, acceso a la información pública, debido proceso). Vea [GOVERNANCE.md](GOVERNANCE.md).

Licencia [Apache 2.0](LICENSE).
