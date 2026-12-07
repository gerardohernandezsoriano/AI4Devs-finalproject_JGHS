# CLAUDE.md · PostulaTrack

Contexto del proyecto para Claude Code. La fuente de verdad del producto es `readme.md`: léelo antes de implementar cualquier historia o ticket. Si el código y `readme.md` no coinciden, avisa antes de cambiar cualquiera de los dos.

## Proyecto

PostulaTrack es una aplicación web para personas que buscan empleo (recién egresados, cambio de empleo, desempleados, cambio de carrera). Sirve para registrar postulaciones, moverlas por etapas con historial, dar seguimiento y ver métricas.

Es el proyecto final del curso AI4Devs, con entregas por fases (documentación, MVP parcial y entrega final). Los prompts relevantes se documentan en `prompts.md` (máximo 3 por sección).

## Alcance del MVP

- **Un solo usuario y sin autenticación.** El módulo `auth`, la sesión por cookie y el token Bearer son **post-MVP**. No los implementes salvo que se pida.
- **Preparado para multiusuario.** Las tablas principales llevan `user_id` y los servicios reciben el usuario actual como parámetro. En el MVP, `core/dependencies.py` devuelve siempre el usuario único que crea `seed.py`.
- **Historias del MVP:** registrar postulación (HU-01), cambiar etapa con historial (HU-02), seguimientos y vencidos, y métricas (HU-05). Ver la sección 5 de `readme.md`.
- **Opcional:** contactos y prellenado desde el texto de una vacante. Solo si se pide.

## Stack

- Python 3.12+, FastAPI, Uvicorn
- Jinja2 + HTMX para la web y Chart.js para las gráficas (sin frameworks de JavaScript)
- PostgreSQL 16, SQLAlchemy 2.0 (estilo `Mapped` / `mapped_column`), psycopg 3, Alembic
- Pydantic v2 para los esquemas
- Typer para la CLI (`postulatrack`)
- pytest para las pruebas y ruff para el lint

## Arquitectura: monolito modular en capas

Una sola aplicación FastAPI sirve las vistas HTML (con HTMX), la API JSON (`/api/v1`) y la CLI. La lógica de negocio vive en la capa de servicios, que comparten los tres canales: cada regla se implementa una sola vez. El detalle está en las secciones 2.1 a 2.3 de `readme.md`.

```
app/
├── main.py            # app FastAPI: monta web (/) y API (/api/v1)
├── cli.py             # entrada de la CLI (Typer)
├── core/              # config, database, security, dependencies, errors
├── modules/<módulo>/  # applications, follow_ups, metrics, contacts (opcional), auth (post-MVP)
│   ├── web.py         # presentación: vistas HTML / fragmentos HTMX
│   ├── api.py         # presentación: endpoints JSON
│   ├── cli.py         # presentación: comandos (p. ej. `postulatrack followups`)
│   ├── service.py     # servicios: reglas de negocio
│   ├── repository.py  # datos: consultas
│   ├── models.py      # datos: modelos SQLAlchemy
│   └── schemas.py     # esquemas Pydantic
├── templates/         # base.html, páginas por módulo y partials/ para HTMX
└── static/
migrations/            # Alembic
tests/unit/            # servicios, sin HTTP
tests/integration/     # api/, web/, cli/ contra PostgreSQL real
```

### Reglas que siempre se cumplen

1. Las dependencias van hacia abajo: presentación → servicios → datos. `core/` puede usarse desde cualquier capa.
2. `web.py`, `api.py` y `cli.py` **no contienen reglas de negocio**: traducen la entrada, llaman al servicio y formatean la salida.
3. Un módulo usa a otro **solo a través de su `service.py`**, nunca importando sus modelos ni su repositorio.
4. Los servicios no conocen HTTP, HTML ni la terminal. Lanzan excepciones de negocio, y cada adaptador las traduce a fragmento HTML, a código HTTP con JSON o a un mensaje en consola.
5. El esquema de la base de datos solo cambia mediante migraciones de Alembic, que se revisan a mano antes de aplicarlas.
6. La máquina de estados de las etapas vive en `modules/applications/stages.py`.
7. Toda consulta filtra por `user_id`, aunque en el MVP haya un solo usuario.

## Convenciones

- Código, nombres de variables, tablas y commits **en inglés**. Textos de la interfaz **en español**.
- Las peticiones HTMX (cabecera `HX-Request`) reciben fragmentos de `templates/partials/`; las demás reciben la página completa.
- Las fechas se guardan en UTC (`timestamptz`) y se muestran en la zona horaria local.
- Ramas `feature/<ticket>` y Pull Requests a `main`.

## Comandos

> Se irán confirmando conforme se cree el proyecto. Si un comando no existe todavía, créalo o avisa.

```bash
docker compose up -d db          # PostgreSQL 16 local
pip install -e ".[dev]"          # dependencias y comando `postulatrack`
alembic upgrade head             # migraciones
postulatrack seed                # usuario único y datos de ejemplo
uvicorn app.main:app --reload    # app en http://localhost:8000 (API en /docs)
postulatrack followups           # seguimientos vencidos en la terminal
pytest                           # pruebas
ruff check . && ruff format .    # lint y formato
```

## Cómo trabajar en este repo

- Una historia o ticket por tarea. Antes de escribir código, resume el plan de cambios por archivo.
- Cada historia se considera terminada cuando todos sus criterios de aceptación (sección 5 de `readme.md`) tienen pruebas automáticas en verde.
- Escribe primero las pruebas del servicio (unitarias) y después las del adaptador (integración).
- No agregues dependencias nuevas sin mencionarlo.
- No modifiques `readme.md` ni `prompts.md` salvo que se pida.

## Pendientes por definir en `readme.md` (pregunta antes de asumir)

- **Nombres de las etapas.** HU-01 usa `APLICADO` y HU-05 usa `ENTREVISTA` y `RECHAZADO`, mientras que HU-02 menciona Rechazado, Retirado y Sin respuesta. Falta fijar la lista final de etapas y estados de cierre.
- **Métricas.** HU-05 remite a "la sección 4.7" para la definición de cada métrica, pero esa sección no existe todavía.
- **Criterio de éxito del MVP** (sección 1.1) vacío.
- **Secciones 3 (modelo de datos) y 4 (API) sin completar.** Al implementarlas, incluir `user_id` en las tablas principales.
