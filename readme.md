## Índice

0. [Ficha del proyecto](#0-ficha-del-proyecto)
1. [Descripción general del producto](#1-descripción-general-del-producto)
2. [Arquitectura del sistema](#2-arquitectura-del-sistema)
3. [Modelo de datos](#3-modelo-de-datos)
4. [Especificación de la API](#4-especificación-de-la-api)
5. [Historias de usuario](#5-historias-de-usuario)
6. [Tickets de trabajo](#6-tickets-de-trabajo)
7. [Pull requests](#7-pull-requests)

---

## 0. Ficha del proyecto

### **0.1. Tu nombre completo: José Gerardo Hernandez Soriano

### **0.2. Nombre del proyecto: Postulatrack

### **0.3. Descripción breve del proyecto: Aplicación para gestionar de manera más sencilla postulaciones para cualquier persona en busaca de empleo

### **0.4. URL del proyecto:**

https://github.com/gerardohernandezsoriano/AI4Devs-finalproject_JGHS

### 0.5. URL o archivo comprimido del repositorio

https://github.com/gerardohernandezsoriano/AI4Devs-finalproject_JGHS


---

## 1. Descripción general del producto

>PostulaTrack es una aplicación web para personas que buscan empleo: recién egresados, profesionales que cambian de trabajo, personas desempleadas o en transición de carrera. Les permite centralizar y dar seguimiento a todas sus postulaciones en un solo lugar. Hoy la mayoría lleva esto en hojas de cálculo, notas o de memoria, y por eso pierde el rastro de en qué etapa va cada proceso, cuándo debe dar seguimiento y qué le está funcionando. Con PostulaTrack cada postulación se registra, avanza por etapas, guarda su historial de seguimientos y alimenta métricas que ayudan al usuario a ajustar su estrategia de búsqueda.

### **1.1. Objetivo:**

Construir una aplicación web de un solo usuario que centralice las postulaciones, controle su avance por etapas con historial, avise qué procesos necesitan seguimiento y muestre métricas básicas de la búsqueda.

**Alcance del MVP y fases posteriores:** el MVP es de un solo usuario y no incluye autenticación. La autenticación y el soporte multiusuario (módulo `auth`, sesión por cookie para la web y token Bearer para la API) quedan para una fase posterior. Mientras tanto, la privacidad de la información (N7) se protege con una contraseña única de acceso al sitio publicado (sección 2.5), que no distingue usuarios. El diseño ya contempla esa fase: las tablas incluyen `user_id` y los servicios reciben el usuario actual, de modo que añadir `auth` no exigirá cambiar el modelo de datos ni las reglas de negocio.

**Criterio de éxito del MVP:** el MVP se considera exitoso cuando:

1. Todos los criterios de aceptación de HU-01, HU-02, HU-03 y HU-05 tienen pruebas automáticas en verde.
2. Una persona puede completar el flujo principal sin ayuda: registrar una postulación, cambiarla de etapa, añadir un seguimiento y consultar sus métricas.
3. Registrar una postulación con los datos mínimos (empresa y puesto) toma menos de un minuto.
4. El proyecto se instala y arranca en local siguiendo solo las instrucciones de la sección 1.4.


### **1.2. Características y funcionalidades principales:**

> Necesidades identificadas
ID	Necesidad del usuario
N1	Tener en un solo lugar todas las vacantes a las que aplicó, con sus datos clave.
N2	Saber en qué etapa va cada proceso y cómo ha avanzado.
N3	No olvidar dar seguimiento ni perder el contexto de cada interacción con la empresa.
N4	Saber qué le está funcionando para ajustar su estrategia de búsqueda.
N5	Registrar las postulaciones rápido, sin trabajo manual repetitivo.
N6	No perder los datos de reclutadores y referidos.
N7	Que su información de búsqueda sea privada y esté disponible desde cualquier dispositivo. (Cubierta parcialmente en el MVP; completa con la fase de autenticación).

### **1.3. Diseño y experiencia de usuario:**

> Proporciona imágenes y/o videotutorial mostrando la experiencia del usuario desde que aterriza en la aplicación, pasando por todas las funcionalidades principales.

### **1.4. Instrucciones de instalación:**

**Requisitos:** Git, Python 3.12 o superior y Docker con Docker Compose. El puerto 5432 debe estar libre para PostgreSQL y el 8000 para la aplicación.

Los comandos son para Linux o macOS. En Windows se pueden usar desde WSL.

```bash
# 1. Descargar el proyecto
git clone https://github.com/gerardohernandezsoriano/AI4Devs-finalproject_JGHS.git
cd AI4Devs-finalproject_JGHS

# 2. Crear el entorno virtual e instalar las dependencias
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 3. Crear la configuración local
cp .env.example .env

# 4. Iniciar PostgreSQL y esperar a que esté listo
docker compose up -d --wait db

# 5. Crear las tablas y el usuario único
alembic upgrade head
postulatrack seed

# 6. Iniciar la aplicación
uvicorn app.main:app --reload
```

La aplicación queda en <http://localhost:8000> y la documentación de la API en <http://localhost:8000/docs>. No hay que compilar el frontend: HTMX se sirve desde `app/static/`.

**Pruebas y lint**

```bash
pytest
ruff check . && ruff format --check .
```

Las pruebas necesitan PostgreSQL iniciado. Usan una base de datos aparte, `postulatrack_test`, que se borra y se crea de nuevo en cada ejecución.

**Con Docker para todo:** `docker compose --profile app up --build` inicia PostgreSQL y la aplicación, y aplica las migraciones. La primera vez hay que crear el usuario con `docker compose exec app postulatrack seed`.

**Detener:** `docker compose --profile app down` conserva los datos. Si se añade `-v`, también se borran.

---

## 2. Arquitectura del Sistema

### **2.1. Diagrama de arquitectura:**
```mermaid
flowchart TB
    subgraph Clientes["Clientes"]
        direction LR
        NAV["🌐 Navegador<br/>HTML + HTMX + Chart.js"]
        EXT["🔌 Cliente HTTP<br/>Swagger /docs, scripts,<br/>futuras apps"]
        TER["⌨️ Terminal<br/>administrador / desarrollador"]
    end

    subgraph Monolito["Monolito modular · una sola aplicación FastAPI"]
        direction TB

        subgraph Presentacion["1 · Capa de presentación (adaptadores de entrada)"]
            direction LR
            WEB["Web<br/>Routers HTML + Jinja2<br/>páginas y fragmentos HTMX<br/>sesión por cookie + CSRF (post-MVP)"]
            API["API JSON /api/v1<br/>Routers REST + Pydantic<br/>token Bearer (post-MVP)"]
            CLI["CLI<br/>Comandos Typer<br/>seed, followups"]
        end

        subgraph Servicios["2 · Capa de servicios (lógica de negocio compartida)"]
            direction LR
            SA["auth<br/>(post-MVP)"]
            SP["applications<br/>registro y etapas"]
            SF["follow_ups<br/>seguimientos y alertas"]
            SM["metrics"]
            SC["contacts<br/>(opcional)"]
        end

        subgraph Datos["3 · Capa de acceso a datos"]
            direction LR
            REPO["Repositorios<br/>consultas por módulo"]
            ORM["Modelos SQLAlchemy 2.x<br/>+ migraciones Alembic"]
        end

        CORE["Núcleo compartido<br/>config · sesión de BD · seguridad · errores"]
    end

    DB[("PostgreSQL")]

    NAV -- "HTTP: formularios / peticiones HTMX<br/>← HTML completo o fragmento" --> WEB
    EXT -- "HTTP: JSON<br/>← JSON" --> API
    TER -- "comandos en proceso" --> CLI

    WEB --> Servicios
    API --> Servicios
    CLI --> Servicios

    Servicios --> REPO
    REPO --> ORM
    ORM -- "SQL" --> DB

    CORE -.-> Presentacion
    CORE -.-> Servicios
    CORE -.-> Datos

    classDef postmvp stroke-dasharray: 5 5
    class SA postmvp
```

> Los elementos marcados como **(post-MVP)** o con borde punteado no forman parte del MVP; `contacts` es opcional si hay tiempo.


### **2.2. Descripción de componentes principales:**

| Componente            | Responsabilidad                                                                                                        | Tecnología                 |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| **Vistas HTML**       | Lista con selector de etapa, formularios, detalle, seguimientos y métricas. Devuelven páginas completas o fragmentos para HTMX. | Jinja2 + HTMX              |
| **API JSON**          | Contrato público y verificable (pruebas automáticas e integraciones futuras).                                          | FastAPI + Pydantic         |
| **Capa de servicios** | Reglas de negocio: máquina de estados, cálculo de seguimientos vencidos y de métricas. No conoce HTTP.                 | Python                     |
| **Acceso a datos**    | Modelos, sesiones y transacciones.                                                                                     | SQLAlchemy 2.0 + psycopg 3 |
| **Migraciones**       | Versionado del esquema.                                                                                                | Alembic                    |
| **Autenticación (post-MVP)** | Inicio de sesión, sesión por cookie con CSRF para la web y token Bearer para la API. No forma parte del MVP (un solo usuario). | FastAPI + passlib + PyJWT |
| **CLI**               | Comando `postulatrack followups` para consultar seguimientos desde la terminal o con cron.                             | Typer                      |
| **Base de datos**     | Persistencia; garantiza la integridad con restricciones, llaves foráneas y tipos enumerados.                           | PostgreSQL 16              |

### **2.3. Descripción de alto nivel del proyecto y estructura de ficheros**

El proyecto sigue el patrón de **monolito modular en capas** de la sección 2.1. El código se organiza primero por **módulo de negocio** (`auth`, `applications`, `follow_ups`, `metrics`, `contacts`) y, dentro de cada módulo, por **capa**:

- **Presentación:** `web.py`, `api.py` y `cli.py`.
- **Servicios:** `service.py`.
- **Acceso a datos:** `repository.py` y `models.py`.

Las vistas HTML, la API JSON y la CLI son solo adaptadores de entrada: traducen la petición, llaman al mismo servicio y formatean la respuesta. Así cada regla de negocio se implementa una sola vez.

```
AI4Devs-finalproject_JGHS/
├── app/
│   ├── main.py                    # Crea la app FastAPI y monta las vistas web (/) y la API (/api/v1)
│   ├── cli.py                     # Punto de entrada de la CLI `postulatrack` (Typer)
│   ├── core/                      # Núcleo compartido por todos los módulos
│   │   ├── config.py              #   Configuración desde variables de entorno
│   │   ├── database.py            #   Motor, sesión y transacciones (SQLAlchemy 2.0 + psycopg 3)
│   │   ├── security.py            #   Contraseña de acceso al sitio y control de origen; hash, sesión y token Bearer (post-MVP)
│   │   ├── models.py              #   Modelo AppUser (tabla app_user), dueño de los datos
│   │   ├── dependencies.py        #   Dependencias de FastAPI (sesión de BD, usuario actual; en el MVP, el usuario único)
│   │   └── errors.py              #   Excepciones de negocio y su traducción a HTML, JSON o consola
│   ├── modules/                   # Un paquete por módulo de negocio
│   │   ├── auth/                  #   Inicio de sesión y emisión de tokens (post-MVP)
│   │   ├── applications/          #   Postulaciones y etapas
│   │   │   ├── web.py             #     Presentación: vistas HTML (lista con selector de etapa, formulario, detalle)
│   │   │   ├── api.py             #     Presentación: endpoints JSON /api/v1/applications
│   │   │   ├── service.py         #     Servicios: alta, edición y cambio de etapa
│   │   │   ├── stages.py          #     Servicios: máquina de estados (etapas y transiciones válidas)
│   │   │   ├── repository.py      #     Datos: consultas y escrituras
│   │   │   ├── models.py          #     Datos: modelos SQLAlchemy (application, stage_history)
│   │   │   └── schemas.py         #     Esquemas Pydantic de entrada y salida
│   │   ├── follow_ups/            #   Seguimientos y cálculo de vencidos
│   │   │   ├── web.py · api.py · service.py · repository.py · models.py · schemas.py
│   │   │   └── cli.py             #     Comando `postulatrack followups` (terminal o cron)
│   │   ├── metrics/               #   Cálculo de métricas (lee datos vía servicios de otros módulos)
│   │   │   └── web.py · api.py · service.py · schemas.py
│   │   └── contacts/              #   Contactos por postulación (opcional)
│   ├── templates/                 # Plantillas Jinja2
│   │   ├── base.html              #   Layout común (carga HTMX y Chart.js)
│   │   ├── applications/          #   Páginas del módulo (lista, detalle, formulario)
│   │   ├── follow_ups/
│   │   ├── metrics/
│   │   └── partials/              #   Fragmentos que devuelve HTMX (tarjeta, columna, historial, alertas)
│   ├── static/                    # CSS, iconos, el JS mínimo y HTMX (vendor/)
│   └── seed.py                    # Usuario único y datos de ejemplo para desarrollo y demo
├── migrations/                    # Migraciones de Alembic (versiones del esquema de PostgreSQL)
│   └── versions/
├── tests/
│   ├── unit/                      # Pruebas de servicios: máquina de estados, vencidos, métricas (sin HTTP)
│   ├── integration/               # Pruebas con PostgreSQL real
│   │   ├── api/                   #   Contrato de la API JSON
│   │   ├── web/                   #   Vistas HTML y respuestas HTMX
│   │   └── cli/                   #   Comandos de la CLI
│   └── conftest.py                # Fixtures: base de datos de pruebas, cliente HTTP, datos de ejemplo
├── docs/                          # Diagramas y material de apoyo (capturas, video)
├── .github/workflows/ci.yml       # Integración continua: lint y pruebas en cada push y PR
├── .env.example                   # Variables de entorno de ejemplo (sin secretos)
├── alembic.ini                    # Configuración de Alembic
├── docker-compose.yml             # PostgreSQL 16 (y la app) para desarrollo local
├── Dockerfile                     # Imagen de la aplicación
├── pyproject.toml                 # Dependencias, herramientas (ruff, pytest) y script `postulatrack`
├── readme.md
└── prompts.md
```

**Propósito de las carpetas principales**

| Carpeta | Propósito |
|---|---|
| `app/` | Código de la aplicación: un único proceso FastAPI más el punto de entrada de la CLI. |
| `app/core/` | Piezas transversales que usan todas las capas: configuración, conexión y transacciones de la base de datos, usuario dueño de los datos, seguridad y manejo de errores. No contiene reglas de negocio. |
| `app/modules/` | Corazón del monolito modular. Cada subcarpeta es un módulo de negocio autocontenido con sus tres capas. Un módulo solo usa a otro a través de su `service.py`, nunca a través de sus modelos o repositorios. |
| `app/modules/<módulo>/web.py` · `api.py` · `cli.py` | Capa de presentación: adaptadores de entrada para el navegador (HTML/HTMX), los clientes HTTP (JSON) y la terminal. No contienen lógica de negocio. |
| `app/modules/<módulo>/service.py` | Capa de servicios: reglas de negocio (máquina de estados, seguimientos vencidos, métricas). No conoce HTTP ni la terminal, por eso la comparten web, API y CLI. |
| `app/modules/<módulo>/repository.py` · `models.py` | Capa de acceso a datos: modelos SQLAlchemy y consultas del módulo. |
| `app/templates/` | Plantillas Jinja2: páginas completas por módulo y fragmentos (`partials/`) que HTMX inserta sin recargar la página. |
| `app/static/` | Archivos estáticos servidos al navegador (CSS, iconos, JS mínimo). |
| `migrations/` | Historial versionado del esquema de PostgreSQL con Alembic: tablas, llaves foráneas, restricciones y tipos enumerados. |
| `tests/` | Pruebas automáticas con pytest: `unit/` valida los servicios de forma aislada e `integration/` valida cada adaptador (API, web y CLI) contra una base PostgreSQL real. |
| `docs/` | Diagramas, capturas y material de apoyo para la documentación. |
| `.github/workflows/` | Pipeline de integración continua que ejecuta el linter y las pruebas en cada cambio. |

**Reglas del patrón**

1. Las dependencias van siempre hacia abajo: presentación → servicios → datos. `core/` puede usarse desde cualquier capa.
2. Los adaptadores (`web.py`, `api.py`, `cli.py`) no contienen reglas de negocio.
3. Los servicios lanzan excepciones de negocio (por ejemplo `InvalidStageTransition`), y cada adaptador las traduce a su formato: fragmento HTML con el error, código HTTP con JSON o mensaje en la consola.
4. Las migraciones son la única forma de cambiar el esquema de la base de datos.
5. **Preparado para multiusuario:** aunque el MVP es de un solo usuario, las tablas principales incluyen `user_id` y los servicios reciben el usuario actual como parámetro. En el MVP, `dependencies.py` devuelve siempre el usuario único (creado por `seed.py`); en la fase posterior, el módulo `auth` lo sustituye por el usuario autenticado sin tocar servicios ni modelos.

**Formularios y errores con HTMX**

HTMX 2 envía los datos como formulario (`application/x-www-form-urlencoded`), no como JSON, y por defecto no inserta en la página las respuestas `4xx` y `5xx`. Por eso:

1. Las rutas de `web.py` leen los datos del formulario y los validan con los esquemas Pydantic del módulo. Los campos opcionales vacíos llegan como texto vacío y se convierten en `None`. Solo `api.py` recibe JSON.
2. Si la validación falla, `web.py` responde `422` con el fragmento HTML del formulario, los mensajes y los valores que escribió el usuario, no con el JSON de error de FastAPI. Un posible duplicado responde `409` con el aviso y la opción de confirmar.
3. `base.html` configura HTMX para que inserte las respuestas `409` y `422`. Los demás errores no se insertan y muestran un mensaje general mediante el evento `htmx:responseError`:

```html
<meta name="htmx-config" content='{"responseHandling": [
  {"code": "204", "swap": false},
  {"code": "[23]..", "swap": true},
  {"code": "409|422", "swap": true},
  {"code": "[45]..", "swap": false, "error": true}
]}'>
```

FastAPI necesita la dependencia `python-multipart` para leer formularios.

### **2.4. Infraestructura y despliegue**

> Diseño previsto: se confirmará cuando exista el primer despliegue.

```mermaid
flowchart LR
    DEV["Desarrollo local<br/>Docker Compose: PostgreSQL 16"]
    USR["🌐 Navegador<br/>o cliente HTTP"]

    subgraph GitHub
        REPO["Repositorio<br/>rama main"]
        CI["GitHub Actions<br/>ruff + pytest"]
    end

    subgraph Render["Render · servicio web"]
        APP["Contenedor Docker<br/>Uvicorn + FastAPI<br/>contraseña de acceso"]
    end

    subgraph Neon
        DB[("PostgreSQL 16")]
    end

    DEV -- "Pull Request" --> REPO
    REPO --> CI
    CI -- "pruebas en verde: despliegue" --> APP
    USR -- "HTTPS" --> APP
    APP -- "SQL sobre TLS" --> DB
```

| Entorno | Aplicación | Base de datos | Contraseña de acceso |
|---|---|---|---|
| **Local** | Uvicorn con recarga automática | PostgreSQL 16 en Docker Compose | Desactivada si no se configura |
| **CI** | pytest en GitHub Actions | PostgreSQL 16 como servicio del workflow | La configuran las pruebas que la verifican |
| **Producción** | Contenedor Docker en Render | PostgreSQL 16 en Neon | Obligatoria |

**Proceso de despliegue**

1. Se abre un Pull Request de `feature/<ticket>` a `main` y GitHub Actions ejecuta el lint y las pruebas.
2. Al fusionar en `main`, Render construye la imagen del `Dockerfile` cuando las comprobaciones de CI terminan en verde.
3. Al arrancar, el contenedor ejecuta `alembic upgrade head` y después Uvicorn. Si la migración falla, la versión nueva no llega a arrancar.
4. Render comprueba `GET /health` antes de enviar tráfico a la versión nueva.
5. Solo la primera vez, se ejecuta `postulatrack seed` desde el equipo local con la `DATABASE_URL` de Neon, para crear el usuario único y los datos de ejemplo.

**Variables de entorno**

| Variable | Uso |
|---|---|
| `ENVIRONMENT` | `local` o `production`. |
| `DATABASE_URL` | Conexión a PostgreSQL. En producción incluye `sslmode=require`. |
| `SITE_USERNAME` / `SITE_PASSWORD` | Credenciales únicas de acceso al sitio. |
| `APP_TIMEZONE` | Zona horaria para mostrar fechas y calcular "hoy", porque el servidor puede estar en otra zona. |

**Limitaciones de los planes gratuitos:** Render suspende la aplicación tras un periodo sin uso, por lo que la primera visita puede tardar. Neon limita el almacenamiento y las horas de cómputo, y también suspende la base de datos cuando está inactiva.

### **2.5. Seguridad**

> Diseño previsto: se añadirán ejemplos del código cuando esté implementado.

**Contraseña de acceso al sitio.** El MVP no tiene cuentas ni inicio de sesión, pero en producción todo el sitio queda detrás de una credencial única (HTTP Basic), para que los datos no sean públicos. No sustituye al módulo `auth` (post-MVP): no identifica a personas distintas y todas las operaciones siguen actuando sobre el usuario único.

- Se comprueba en `core/security.py` para todas las rutas: web, API, archivos estáticos y `/docs`. La única excepción es `/health`, que solo responde si la aplicación está viva y no muestra datos.
- Sin credenciales válidas responde `401` con la cabecera `WWW-Authenticate: Basic`.
- Las credenciales se comparan en tiempo constante con `secrets.compare_digest`.
- Con `ENVIRONMENT=production`, la aplicación no arranca si faltan `SITE_USERNAME` o `SITE_PASSWORD`. Así un error de configuración no deja el sitio abierto.

**Otras prácticas**

| Riesgo | Medida |
|---|---|
| Secretos expuestos | Van en variables de entorno. El repositorio solo contiene `.env.example`, sin valores reales. |
| Tráfico interceptado | HTTPS entre el navegador y Render, y TLS entre la aplicación y Neon. |
| Inyección SQL | Consultas parametrizadas con SQLAlchemy, nunca SQL construido con texto del usuario. |
| XSS | Autoescape de Jinja2 activo. Los links de vacantes solo aceptan `http` y `https`. |
| Peticiones falsificadas desde otro sitio (CSRF) | El navegador reenvía solo las credenciales HTTP Basic, así que las peticiones que modifican datos se rechazan con `403` si su cabecera `Origin` no corresponde al sitio. Los clientes que no envían `Origin`, como los scripts, no se ven afectados. |
| Datos inválidos | Validación con Pydantic en la entrada y restricciones en la base de datos. |
| Acceso a datos de otro usuario | Toda consulta filtra por `user_id`. Un recurso ajeno responde `404`, igual que uno inexistente. |
| Datos personales en logs | Solo se registran identificadores y etapas, nunca notas, contactos ni credenciales. |

La demo publicada solo debe contener datos de ejemplo.

### **2.6. Tests**

> Plan de pruebas: se completará con ejemplos reales conforme se implementen las historias.

Las pruebas usan pytest. Cada historia se considera terminada cuando todos sus criterios de aceptación (sección 5) tienen pruebas automáticas en verde. Primero se escriben las del servicio y después las del adaptador.

| Nivel | Carpeta | Qué valida |
|---|---|---|
| **Unitarias** | `tests/unit/` | Reglas de negocio de los servicios, sin HTTP. |
| **Integración · API** | `tests/integration/api/` | Contrato JSON de la sección 4: códigos de respuesta y cuerpos. |
| **Integración · web** | `tests/integration/web/` | Páginas completas y fragmentos HTMX. |
| **Integración · CLI** | `tests/integration/cli/` | Salida de `postulatrack followups`. |

Las pruebas de integración usan PostgreSQL real, porque el modelo depende de tipos enumerados y restricciones `CHECK`.

**Casos principales**

| Área | Casos |
|---|---|
| **Registro (HU-01)** | Alta válida con su primer historial; empresa o puesto vacíos; fecha por defecto en `applied` y vacía en `saved`; posible duplicado con y sin confirmación. |
| **Etapas (HU-02)** | Cambio válido; misma etapa sin historial; reapertura desde un cierre; salto de `saved` a `hr_interview` con fecha de hoy; descarte de `saved` a `withdrawn` sin fecha. |
| **Seguimientos (HU-03)** | Vencido ayer, hoy y mañana; completado deja de aparecer; actualiza la última actividad; mismo resultado en web y CLI. |
| **Métricas (HU-05)** | Conjunto conocido de postulaciones; sin postulaciones; entrevista que terminó en `rejected`; `saved` sin fecha no cuenta; extremos del rango de fechas. |
| **Formularios web** | Datos enviados como formulario; opcionales vacíos guardados como `NULL`; `422` con fragmento HTML, mensajes y valores escritos; `409` con aviso de duplicado. |
| **Seguridad** | `401` sin credenciales en web, API y `/docs`; `/health` accesible; arranque fallido en producción sin credenciales; `403` con `Origin` ajeno; `404` para recursos de otro usuario. |
| **Base de datos** | Restricciones de T-01 y migraciones de ida y vuelta (`upgrade` y `downgrade`). |

GitHub Actions ejecuta `ruff check .`, `ruff format --check .` y `pytest` en cada push y Pull Request.

---

## 3. Modelo de Datos

**Convenciones de nombres**

| Elemento | Convención | Ejemplo |
|---|---|---|
| Tablas | Singular, `snake_case` | `application`, `stage_history`, `follow_up` |
| Llave primaria | `<tabla>_id`, `bigint` generado por identidad | `application_id` |
| Llave foránea | Mismo nombre que la llave primaria a la que apunta | `follow_up.application_id` |
| Tipos enumerados | `snake_case` | `job_source`, `stage` |
| Modelos de Python | `PascalCase` | `Application`, `StageHistory`, `FollowUp` |

La tabla de usuarios se llama `app_user` porque `user` es palabra reservada en PostgreSQL. Las fechas con hora se guardan en UTC (`timestamptz`) y se muestran en la zona horaria local.

### **3.1. Diagrama del modelo de datos:**
```mermaid
erDiagram
    app_user ||--o{ application : "tiene"
    app_user ||--o{ contact : "tiene (opcional)"
    application ||--o{ stage_history : "registra"
    application ||--o{ follow_up : "tiene"
    application ||--o{ application_contact : "vincula (opcional)"
    contact ||--o{ application_contact : "vincula (opcional)"

    app_user {
        bigint user_id PK
        varchar(100) name "NULL"
        varchar(255) email UK "NULL"
        user_profile profile "NULL"
        timestamptz created_at "NOT NULL DEFAULT now()"
        timestamptz updated_at "NOT NULL DEFAULT now()"
    }

    application {
        bigint application_id PK
        bigint user_id FK "NOT NULL"
        varchar(150) company "NOT NULL"
        varchar(150) position "NOT NULL"
        varchar(500) job_url "NULL"
        job_source source "NOT NULL DEFAULT other"
        date posted_at "NULL"
        date applied_at "NULL"
        work_mode work_mode "NULL"
        varchar(150) location "NULL"
        numeric salary_min "NULL CHECK >= 0"
        numeric salary_max "NULL CHECK >= salary_min"
        priority priority "NOT NULL DEFAULT medium"
        stage current_stage "NOT NULL DEFAULT applied"
        text notes "NULL"
        timestamptz last_activity_at "NOT NULL DEFAULT now()"
        timestamptz created_at "NOT NULL DEFAULT now()"
        timestamptz updated_at "NOT NULL DEFAULT now()"
    }

    stage_history {
        bigint stage_history_id PK
        bigint application_id FK "NOT NULL ON DELETE CASCADE"
        stage from_stage "NULL"
        stage to_stage "NOT NULL"
        varchar(500) note "NULL"
        timestamptz changed_at "NOT NULL DEFAULT now()"
    }

    follow_up {
        bigint follow_up_id PK
        bigint application_id FK "NOT NULL ON DELETE CASCADE"
        follow_up_type type "NOT NULL"
        timestamptz occurred_at "NOT NULL"
        text description "NOT NULL"
        varchar(255) next_action "NULL"
        date next_action_due "NULL"
        boolean completed "NOT NULL DEFAULT false"
        timestamptz created_at "NOT NULL DEFAULT now()"
        timestamptz updated_at "NOT NULL DEFAULT now()"
    }

    contact {
        bigint contact_id PK
        bigint user_id FK "NOT NULL"
        varchar(150) name "NOT NULL"
        contact_type type "NOT NULL"
        varchar(150) company "NULL"
        varchar(255) email "NULL"
        varchar(30) phone "NULL"
        varchar(500) linkedin_url "NULL"
        text notes "NULL"
        timestamptz created_at "NOT NULL DEFAULT now()"
        timestamptz updated_at "NOT NULL DEFAULT now()"
    }

    application_contact {
        bigint application_id PK,FK "ON DELETE CASCADE"
        bigint contact_id PK,FK "ON DELETE CASCADE"
    }
```

### **3.2. Descripción de entidades principales:**

#### `app_user` · Usuario

Persona que usa la aplicación. En el MVP solo existe un registro, creado por `seed.py`, y `core/dependencies.py` lo devuelve como usuario actual. Su único propósito es servir de dueño de los datos para que añadir multiusuario no exija cambiar el modelo.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `user_id` | `bigint` | PK, identidad | Identificador del usuario. |
| `name` | `varchar(100)` | NULL | Nombre para mostrar. |
| `email` | `varchar(255)` | NULL, UNIQUE | Correo. Será obligatorio cuando exista autenticación. |
| `profile` | `user_profile` | NULL | Perfil de búsqueda del usuario. |
| `created_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de creación. |
| `updated_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de última modificación. |

*Post-MVP:* el módulo `auth` añadirá `password_hash varchar(255)` y hará obligatorio `email`, mediante una migración.

**Relaciones:** 1:N con `application` y 1:N con `contact` (opcional).

#### `application` · Postulación

Una vacante a la que el usuario aplicó, o que guardó para aplicar después, con sus datos clave y su etapa actual.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `application_id` | `bigint` | PK, identidad | Identificador de la postulación. |
| `user_id` | `bigint` | FK → `app_user`, NOT NULL | Dueño de la postulación. |
| `company` | `varchar(150)` | NOT NULL | Empresa. |
| `position` | `varchar(150)` | NOT NULL | Puesto. |
| `job_url` | `varchar(500)` | NULL | Link de la vacante. |
| `source` | `job_source` | NOT NULL, DEFAULT `other` | Dónde encontró la vacante. |
| `posted_at` | `date` | NULL | Fecha de publicación de la vacante. |
| `applied_at` | `date` | NULL | Fecha de postulación. Si el usuario no la indica, el servicio usa la fecha de hoy al registrar en `applied` y la deja vacía al registrar en `saved`. |
| `work_mode` | `work_mode` | NULL | Modalidad de trabajo. |
| `location` | `varchar(150)` | NULL | Ubicación. |
| `salary_min` | `numeric` | NULL, CHECK `>= 0` | Salario mínimo ofrecido. |
| `salary_max` | `numeric` | NULL, CHECK `>= salary_min` | Salario máximo ofrecido. |
| `priority` | `priority` | NOT NULL, DEFAULT `medium` | Prioridad que le da el usuario. |
| `current_stage` | `stage` | NOT NULL, DEFAULT `applied` | Etapa actual. Solo cambia a través del servicio de cambio de etapa. |
| `notes` | `text` | NULL | Notas libres. |
| `last_activity_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Última actividad: se actualiza al cambiar de etapa y al registrar un seguimiento. |
| `created_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de creación. |
| `updated_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de última modificación. |

**Índices:** `(user_id, current_stage)` y `(user_id, last_activity_at)`.

**Posibles duplicados:** no hay restricción `UNIQUE`, porque el usuario puede aplicar a dos vacantes distintas con el mismo puesto en la misma empresa. El servicio considera *posible duplicado* otra postulación del mismo usuario con la misma `company` y `position` (sin distinguir mayúsculas y minúsculas) y la misma `applied_at`. Las postulaciones sin `applied_at` no se comparan. Si hay coincidencia avisa, y el usuario decide si la guarda de todos modos (HU-01).

**Relaciones:** N:1 con `app_user`; 1:N con `stage_history` y `follow_up`; N:M con `contact` a través de `application_contact` (opcional).

#### `stage_history` · Historial de etapas

Un registro por cada cambio de etapa de una postulación, incluido el registro inicial al crearla.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `stage_history_id` | `bigint` | PK, identidad | Identificador del registro. |
| `application_id` | `bigint` | FK → `application`, NOT NULL, ON DELETE CASCADE | Postulación a la que pertenece. |
| `from_stage` | `stage` | NULL | Etapa anterior. Es `NULL` solo en el registro inicial. |
| `to_stage` | `stage` | NOT NULL | Etapa nueva. |
| `note` | `varchar(500)` | NULL | Nota opcional del usuario. |
| `changed_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha y hora del cambio. |

**Restricciones:** CHECK `from_stage IS DISTINCT FROM to_stage`, porque elegir la misma etapa no genera historial (HU-02).
**Índices:** `(application_id, changed_at)`.
**Relaciones:** N:1 con `application`. No tiene `user_id`: las consultas filtran por usuario mediante un join con `application`.

#### `follow_up` · Seguimiento

Cada interacción con la empresa (correo, llamada, mensaje, entrevista…) y, opcionalmente, la próxima acción pendiente con su fecha límite.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `follow_up_id` | `bigint` | PK, identidad | Identificador del seguimiento. |
| `application_id` | `bigint` | FK → `application`, NOT NULL, ON DELETE CASCADE | Postulación a la que pertenece. |
| `type` | `follow_up_type` | NOT NULL | Tipo de interacción. |
| `occurred_at` | `timestamptz` | NOT NULL | Cuándo ocurrió la interacción. |
| `description` | `text` | NOT NULL | Qué pasó. |
| `next_action` | `varchar(255)` | NULL | Próxima acción a realizar. |
| `next_action_due` | `date` | NULL | Fecha límite de la próxima acción. |
| `completed` | `boolean` | NOT NULL, DEFAULT `false` | Si la próxima acción ya se realizó. |
| `created_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de creación. |
| `updated_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de última modificación. |

**Seguimiento vencido:** `next_action_due < hoy` (en la zona horaria local) y `completed = false`.
**Índices:** `(application_id, occurred_at)` y `(next_action_due)` filtrado por `completed = false`.
**Relaciones:** N:1 con `application`. No tiene `user_id`: las consultas filtran por usuario mediante un join con `application`.

#### `contact` · Contacto (opcional)

Reclutadores y referidos del usuario. Forma parte de la funcionalidad opcional y solo se implementa si hay tiempo.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `contact_id` | `bigint` | PK, identidad | Identificador del contacto. |
| `user_id` | `bigint` | FK → `app_user`, NOT NULL | Dueño del contacto. |
| `name` | `varchar(150)` | NOT NULL | Nombre. |
| `type` | `contact_type` | NOT NULL | Tipo de contacto. |
| `company` | `varchar(150)` | NULL | Empresa donde trabaja. |
| `email` | `varchar(255)` | NULL | Correo. |
| `phone` | `varchar(30)` | NULL | Teléfono. |
| `linkedin_url` | `varchar(500)` | NULL | Perfil de LinkedIn. |
| `notes` | `text` | NULL | Notas libres. |
| `created_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de creación. |
| `updated_at` | `timestamptz` | NOT NULL, DEFAULT `now()` | Fecha de última modificación. |

**Relaciones:** N:1 con `app_user`; N:M con `application` a través de `application_contact`.

#### `application_contact` · Postulación–contacto (opcional)

Tabla intermedia de la relación N:M entre postulaciones y contactos.

| Columna | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `application_id` | `bigint` | PK, FK → `application`, ON DELETE CASCADE | Postulación. |
| `contact_id` | `bigint` | PK, FK → `contact`, ON DELETE CASCADE | Contacto. |

#### Tipos enumerados

Los valores se guardan en inglés; la interfaz muestra la etiqueta en español.

| Enum | Valores |
|---|---|
| `user_profile` | `recent_graduate` (Recién egresado), `job_changer` (Cambio de empleo), `unemployed` (Desempleado), `career_changer` (Cambio de carrera) |
| `job_source` | `linkedin`, `occ`, `indeed`, `company_site`, `referral`, `other` |
| `work_mode` | `remote` (Remoto), `hybrid` (Híbrido), `onsite` (Presencial) |
| `priority` | `low` (Baja), `medium` (Media), `high` (Alta) |
| `follow_up_type` | `email` (Correo), `call` (Llamada), `message` (Mensaje), `interview` (Entrevista), `other` (Otro) |
| `contact_type` *(opcional)* | `recruiter` (Reclutador), `referral` (Referido), `other` (Otro) |

**Etapas (`stage`).** La máquina de estados vive en `modules/applications/stages.py`. Se permite cualquier transición entre etapas distintas: avanzar, saltar, retroceder o reabrir (HU-02).

| Valor | Etiqueta | Grupo |
|---|---|---|
| `saved` | Guardada | En proceso |
| `applied` | Aplicado | En proceso |
| `in_review` | En revisión | En proceso |
| `hr_interview` | Entrevista RR. HH. | En proceso |
| `technical_interview` | Entrevista técnica | En proceso |
| `assessment` | Evaluación | En proceso |
| `offer` | Oferta | En proceso |
| `hired` | Contratado | Cierre positivo |
| `rejected` | Rechazado | Cierre negativo |
| `withdrawn` | Retirado | Cierre negativo |
| `no_response` | Sin respuesta | Cierre negativo |

**Etapa inicial:** al registrar una postulación el usuario elige `applied` (por defecto) o `saved` (vacante guardada sin aplicar todavía).

**Fecha de postulación de una vacante guardada:** una postulación en `saved` puede no tener `applied_at`. Al pasar a cualquier otra etapa, excepto `withdrawn` y `no_response`, si sigue vacía toma la fecha de hoy; si ya tenía una, se conserva. Así, una vacante descartada sin haber aplicado sigue sin contar en las métricas.

#### Definición de las métricas

Las métricas se calculan sobre las postulaciones del usuario que tienen `applied_at`; las vacantes guardadas sin aplicar no cuentan. "Alguna vez" significa que la etapa aparece como `to_stage` en `stage_history`, aunque la etapa actual sea otra.

| Métrica | Campo en la API | Definición |
|---|---|---|
| Total | `total_applications` | Número de postulaciones con `applied_at`. |
| Tasa de respuesta | `response_rate` | Postulaciones que alguna vez llegaron a `in_review`, `hr_interview`, `technical_interview`, `assessment`, `offer`, `hired` o `rejected`, divididas entre el total. Vale 0 si el total es 0. |
| Entrevistas | `interviews` | Postulaciones que alguna vez pasaron por `hr_interview` o `technical_interview`. Cada postulación cuenta una sola vez; `assessment` no cuenta como entrevista. |
| Ofertas | `offers` | Postulaciones que alguna vez llegaron a `offer` o `hired`. Cada postulación cuenta una sola vez. |

**Filtro de fechas:** `date_from` y `date_to` se aplican sobre `applied_at`, ambos inclusive.

---

## 4. Especificación de la API

API JSON versionada bajo `/api/v1`. Las vistas web (HTML con HTMX) no forman parte de este contrato: son otro adaptador que llama a los mismos servicios. En el MVP no hay autenticación de usuarios: todas las operaciones actúan sobre el usuario único. En producción, todas las rutas exigen además la contraseña de acceso al sitio (sección 2.5) y responden `401` sin ella; por ser común a toda la aplicación, no se repite en cada endpoint. La autenticación con token Bearer es post-MVP.

```yaml
openapi: 3.1.0
info:
  title: PostulaTrack API
  version: 0.1.0
  description: >
    API JSON de PostulaTrack. MVP de un solo usuario y sin autenticación;
    todas las operaciones actúan sobre el usuario único.
servers:
  - url: http://localhost:8000/api/v1

components:
  parameters:
    ApplicationId:
      name: application_id
      in: path
      required: true
      schema: { type: integer }
    FollowUpId:
      name: follow_up_id
      in: path
      required: true
      schema: { type: integer }
  responses:
    NotFound:
      description: El recurso no existe o no pertenece al usuario.
      content:
        application/json:
          schema: { $ref: '#/components/schemas/Error' }
    ValidationError:
      description: Datos inválidos.
      content:
        application/json:
          schema: { $ref: '#/components/schemas/Error' }
  schemas:
    Stage:
      type: string
      enum: [saved, applied, in_review, hr_interview, technical_interview,
             assessment, offer, hired, rejected, withdrawn, no_response]
    FollowUpType:
      type: string
      enum: [email, call, message, interview, other]
    Error:
      type: object
      required: [detail]
      properties:
        detail: { type: string }
        code:   { type: string }
    ApplicationCreate:
      type: object
      required: [company, position]
      properties:
        company:     { type: string, maxLength: 150 }
        position:    { type: string, maxLength: 150 }
        applied_at:  { type: [string, 'null'], format: date, description: "Si se omite: la fecha de hoy con initial_stage applied, o null con saved." }
        posted_at:   { type: string, format: date, description: "Fecha de publicación de la vacante." }
        job_url:     { type: string, format: uri, maxLength: 500 }
        source:      { type: string, enum: [linkedin, occ, indeed, company_site, referral, other], default: other }
        work_mode:   { type: string, enum: [remote, hybrid, onsite] }
        location:    { type: string, maxLength: 150 }
        salary_min:  { type: number, minimum: 0 }
        salary_max:  { type: number, minimum: 0 }
        priority:    { type: string, enum: [low, medium, high], default: medium }
        initial_stage:
          type: string
          enum: [saved, applied]
          default: applied
          description: "Etapa inicial elegida en el formulario: applied (por defecto) o saved."
        notes:       { type: string }
        confirm_duplicate:
          type: boolean
          default: false
          description: "true para guardar aunque exista un posible duplicado."
    Application:
      allOf:
        - $ref: '#/components/schemas/ApplicationCreate'
        - type: object
          properties:
            application_id:   { type: integer }
            current_stage:    { $ref: '#/components/schemas/Stage' }
            last_activity_at: { type: string, format: date-time }
            created_at:       { type: string, format: date-time }
            updated_at:       { type: string, format: date-time }
    StageHistory:
      type: object
      properties:
        stage_history_id: { type: integer }
        from_stage:       { oneOf: [{ $ref: '#/components/schemas/Stage' }, { type: 'null' }] }
        to_stage:         { $ref: '#/components/schemas/Stage' }
        note:             { type: [string, 'null'] }
        changed_at:       { type: string, format: date-time }
    ApplicationDetail:
      allOf:
        - $ref: '#/components/schemas/Application'
        - type: object
          properties:
            stage_history:
              type: array
              description: Orden cronológico inverso.
              items: { $ref: '#/components/schemas/StageHistory' }
            follow_ups:
              type: array
              items: { $ref: '#/components/schemas/FollowUp' }
    PossibleDuplicate:
      type: object
      properties:
        detail:     { type: string }
        code:       { type: string, enum: [possible_duplicate] }
        duplicates:
          type: array
          items: { $ref: '#/components/schemas/Application' }
    StageChange:
      type: object
      required: [to_stage]
      properties:
        to_stage: { $ref: '#/components/schemas/Stage' }
        note:     { type: string, maxLength: 500 }
    FollowUpCreate:
      type: object
      required: [type, occurred_at, description]
      properties:
        type:            { $ref: '#/components/schemas/FollowUpType' }
        occurred_at:     { type: string, format: date-time }
        description:     { type: string }
        next_action:     { type: string, maxLength: 255 }
        next_action_due: { type: string, format: date }
    FollowUp:
      allOf:
        - $ref: '#/components/schemas/FollowUpCreate'
        - type: object
          properties:
            follow_up_id:   { type: integer }
            application_id: { type: integer }
            completed:      { type: boolean }
            overdue:        { type: boolean }
            created_at:     { type: string, format: date-time }
            updated_at:     { type: string, format: date-time }
    FollowUpUpdate:
      type: object
      required: [completed]
      properties:
        completed: { type: boolean }
    Metrics:
      type: object
      description: "Definición de cada métrica en la sección 3.2. Solo cuentan las postulaciones con applied_at."
      properties:
        total_applications: { type: integer }
        response_rate:      { type: number, minimum: 0, maximum: 1 }
        interviews:         { type: integer }
        offers:             { type: integer }

paths:
  /applications:
    post:
      summary: Registrar una postulación (HU-01)
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/ApplicationCreate' }
      responses:
        '201':
          description: Postulación creada en la etapa inicial, con su primer registro de historial.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/Application' }
        '409':
          description: Posible duplicado y `confirm_duplicate` es false. No se guarda nada.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/PossibleDuplicate' }
        '422': { $ref: '#/components/responses/ValidationError' }
    get:
      summary: Listar postulaciones
      parameters:
        - name: stage
          in: query
          schema: { $ref: '#/components/schemas/Stage' }
      responses:
        '200':
          description: Postulaciones del usuario, ordenadas por última actividad (más reciente primero).
          content:
            application/json:
              schema:
                type: array
                items: { $ref: '#/components/schemas/Application' }

  /applications/{application_id}:
    get:
      summary: Detalle de una postulación con historial y seguimientos
      parameters:
        - $ref: '#/components/parameters/ApplicationId'
      responses:
        '200':
          description: Detalle de la postulación.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/ApplicationDetail' }
        '404': { $ref: '#/components/responses/NotFound' }

  /applications/{application_id}/stage:
    patch:
      summary: Cambiar la etapa de una postulación (HU-02)
      parameters:
        - $ref: '#/components/parameters/ApplicationId'
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/StageChange' }
      responses:
        '200':
          description: Etapa actualizada, o sin cambios si es la misma (no se crea historial).
          content:
            application/json:
              schema: { $ref: '#/components/schemas/ApplicationDetail' }
        '404': { $ref: '#/components/responses/NotFound' }
        '422': { $ref: '#/components/responses/ValidationError' }

  /applications/{application_id}/follow-ups:
    post:
      summary: Registrar un seguimiento (HU-03)
      parameters:
        - $ref: '#/components/parameters/ApplicationId'
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/FollowUpCreate' }
      responses:
        '201':
          description: Seguimiento creado. Actualiza `last_activity_at` de la postulación.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/FollowUp' }
        '404': { $ref: '#/components/responses/NotFound' }
        '422': { $ref: '#/components/responses/ValidationError' }
    get:
      summary: Listar los seguimientos de una postulación (HU-03)
      parameters:
        - $ref: '#/components/parameters/ApplicationId'
      responses:
        '200':
          description: Seguimientos de la postulación en orden cronológico inverso.
          content:
            application/json:
              schema:
                type: array
                items: { $ref: '#/components/schemas/FollowUp' }
        '404': { $ref: '#/components/responses/NotFound' }

  /follow-ups/{follow_up_id}:
    patch:
      summary: Marcar un seguimiento como completado o pendiente (HU-03)
      parameters:
        - $ref: '#/components/parameters/FollowUpId'
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: '#/components/schemas/FollowUpUpdate' }
      responses:
        '200':
          description: Seguimiento actualizado.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/FollowUp' }
        '404': { $ref: '#/components/responses/NotFound' }
        '422': { $ref: '#/components/responses/ValidationError' }

  /follow-ups/overdue:
    get:
      summary: Seguimientos vencidos del usuario (HU-03)
      description: "Vencido: next_action_due < hoy (zona horaria local) y completed = false."
      responses:
        '200':
          description: Seguimientos vencidos, del más antiguo al más reciente según `next_action_due`.
          content:
            application/json:
              schema:
                type: array
                items: { $ref: '#/components/schemas/FollowUp' }

  /metrics:
    get:
      summary: Métricas del usuario (HU-05)
      description: "date_from y date_to filtran por applied_at, ambos inclusive."
      parameters:
        - name: date_from
          in: query
          schema: { type: string, format: date }
        - name: date_to
          in: query
          schema: { type: string, format: date }
      responses:
        '200':
          description: Métricas calculadas. Con cero postulaciones, todas valen 0.
          content:
            application/json:
              schema: { $ref: '#/components/schemas/Metrics' }
        '422': { $ref: '#/components/responses/ValidationError' }
```

---

## 5. Historias de Usuario

> Las etapas se nombran con su valor en código y su etiqueta en español (sección 3.2). HU-04 queda reservada.

**Historia de Usuario 1**
**HU-01 · Registrar una postulación**

> **Como** persona en búsqueda de empleo,
> **quiero** registrar una postulación con empresa, puesto, link, fecha de postulación y, si la conozco, fecha de publicación,
> **para** tener todas mis postulaciones centralizadas.

- **Prioridad:** Alta (MVP)
- **Dependencias:** ninguna

**Criterios de aceptación**

1. **Dado** el formulario de alta, **cuando** envío empresa y puesto válidos, **entonces** la postulación se guarda en la etapa elegida en el selector de etapa inicial y aparece en la lista.
2. **Dado** el selector de etapa inicial, **cuando** abro el formulario, **entonces** solo ofrece `applied` (Aplicado), preseleccionada, y `saved` (Guardada).
3. **Dado** que falta la empresa o el puesto, **cuando** envío el formulario, **entonces** veo un error de validación y no se guarda nada.
4. **Dado** que no indico la fecha de postulación, **cuando** guardo, **entonces** se usa la fecha de hoy si la etapa inicial es `applied`, o queda vacía si es `saved`.
5. **Dado** que ya existe una postulación con la misma empresa y puesto (sin distinguir mayúsculas y minúsculas) y la misma fecha de postulación, **cuando** envío el formulario, **entonces** veo un aviso de posible duplicado y no se guarda nada hasta que confirme.
6. **Dado** el aviso de posible duplicado, **cuando** confirmo que es otra vacante, **entonces** la postulación se guarda.
7. **Dado** que se registra una postulación, **cuando** se guarda, **entonces** se crea su primer registro de historial, sin etapa anterior y con la etapa inicial.

**Historia de Usuario 2**
**HU-02 · Cambiar la etapa de una postulación**

> **Como** persona en búsqueda de empleo,
> **quiero** cambiar la etapa de una postulación cuando el proceso avanza o se cierra,
> **para** saber siempre en qué punto está cada proceso y tener su historial.

- **Prioridad:** Alta (MVP)
- **Dependencias:** HU-01

**Criterios de aceptación**

1. **Dado** que veo mi lista o el detalle de una postulación, **cuando** elijo una etapa nueva en el selector, **entonces** la etapa se actualiza sin recargar la página.
2. **Dado** cualquier etapa actual, **cuando** elijo cualquier otra etapa, incluidos los cierres `hired` (Contratado), `rejected` (Rechazado), `withdrawn` (Retirado) y `no_response` (Sin respuesta), **entonces** el cambio se permite (avanzar, saltar, retroceder o reabrir).
3. **Dado** un cambio de etapa, **cuando** se guarda, **entonces** se crea un registro de historial con etapa anterior, etapa nueva, fecha y hora, y la nota opcional que escribí.
4. **Dado** que elijo la misma etapa actual, **cuando** se envía, **entonces** no se crea ningún registro de historial.
5. **Dado** un cambio de etapa, **cuando** se guarda, **entonces** se actualiza la fecha de última actividad de la postulación.
6. **Dado** que abro el detalle, **entonces** veo el historial completo en orden cronológico inverso.
7. **Dado** una postulación en `saved` (Guardada) sin fecha de postulación, **cuando** la paso a cualquier otra etapa que no sea `withdrawn` (Retirado) ni `no_response` (Sin respuesta), **entonces** la fecha de postulación toma la fecha de hoy; si ya tenía una, se conserva.
8. **Dado** una postulación en `saved` (Guardada) sin fecha de postulación, **cuando** la paso a `withdrawn` (Retirado) o `no_response` (Sin respuesta), **entonces** la fecha de postulación sigue vacía.

**Historia de Usuario 3**
**HU-03 · Registrar seguimientos y ver los vencidos**

> **Como** persona en búsqueda de empleo,
> **quiero** registrar cada interacción con la empresa y la próxima acción que debo hacer,
> **para** no olvidar dar seguimiento ni perder el contexto de cada proceso.

- **Prioridad:** Alta (MVP)
- **Dependencias:** HU-01

**Criterios de aceptación**

1. **Dado** el detalle de una postulación, **cuando** registro un seguimiento con tipo, fecha y descripción, **entonces** se guarda y aparece en sus seguimientos en orden cronológico inverso.
2. **Dado** que falta el tipo, la fecha o la descripción, **cuando** envío el formulario, **entonces** veo un error de validación y no se guarda nada.
3. **Dado** un seguimiento nuevo, **cuando** se guarda, **entonces** se actualiza la fecha de última actividad de la postulación.
4. **Dado** un seguimiento con próxima acción no completada cuya fecha límite es anterior a hoy, **cuando** abro la vista de seguimientos o ejecuto `postulatrack followups`, **entonces** aparece como vencido.
5. **Dado** un seguimiento con fecha límite hoy o en el futuro, **cuando** consulto los vencidos, **entonces** no aparece.
6. **Dado** un seguimiento vencido, **cuando** lo marco como completado, **entonces** deja de aparecer en los vencidos.

**Historia de Usuario 4**
**HU-05 · Ver métricas de la búsqueda**

> **Como** persona en búsqueda de empleo,
> **quiero** ver métricas básicas (total, tasa de respuesta, entrevistas y ofertas),
> **para** evaluar si mi estrategia de búsqueda funciona.

- **Prioridad:** Media (MVP)
- **Dependencias:** HU-01, HU-02

**Criterios de aceptación**

1. **Dado** un conjunto conocido de postulaciones, **cuando** abro el panel, **entonces** cada métrica coincide con su definición de la sección 3.2.
2. **Dado** que no hay postulaciones, **cuando** abro el panel, **entonces** todas las métricas valen 0 o están vacías, sin errores.
3. **Dado** una postulación que pasó por una etapa de entrevista y terminó en `rejected` (Rechazado), **cuando** calculo las entrevistas, **entonces** sí cuenta.
4. **Dado** una vacante en `saved` (Guardada) sin fecha de postulación, **cuando** abro el panel, **entonces** no cuenta en ninguna métrica.
5. **Dado** un rango de fechas, **cuando** filtro el panel, **entonces** solo cuentan las postulaciones cuya fecha de postulación está dentro del rango, incluidos los extremos.

---

## 6. Tickets de Trabajo

> Documenta 3 de los tickets de trabajo principales del desarrollo, uno de backend, uno de frontend, y uno de bases de datos. Da todo el detalle requerido para desarrollar la tarea de inicio a fin teniendo en cuenta las buenas prácticas al respecto. 

**Ticket 1**
### T-01 · [Base de datos] Modelos y migración inicial para postulaciones e historial de etapas

| Campo | Valor |
|---|---|
| **Tipo** | Base de datos |
| **Historia** | HU-01, HU-02 |
| **Prioridad** | Alta |
| **Estimación** | 3 puntos |
| **Dependencias** | T-00: proyecto base con conexión a PostgreSQL y tabla `app_user` creada |

**Descripción.** Crear los modelos SQLAlchemy y la migración de Alembic para las tablas `application` y `stage_history` y los enums asociados, según la sección 3.

**Tareas**

1. Definir los enums `job_source`, `work_mode`, `priority` y `stage` como `enum.StrEnum` de Python y tipos `ENUM` de PostgreSQL. `stage` y sus grupos viven en `modules/applications/stages.py`.
2. Crear el modelo `Application` en `modules/applications/models.py` con todas las columnas (incluidas `posted_at` y `applied_at`, ambas opcionales y sin valor por defecto en la base de datos), valores por defecto y restricciones `CHECK` de salario.
3. Crear el modelo `StageHistory` con FK `ON DELETE CASCADE` y `CHECK (from_stage IS DISTINCT FROM to_stage)`.
4. Definir la relación `Application.stage_history` (ordenada por `changed_at` desc). `Application.user_id` es solo una llave foránea: `AppUser` vive en `core/` y no debe depender de un módulo.
5. Crear índices `(user_id, current_stage)`, `(user_id, last_activity_at)` y `(application_id, changed_at)`.
6. Generar la migración con `alembic revision --autogenerate`, revisarla a mano e incluir la creación y eliminación de los enums en `upgrade`/`downgrade`.
7. Añadir a `seed.py` 10 postulaciones de ejemplo en distintas etapas con su historial, incluida al menos una en `saved` sin `applied_at`, todas del usuario único.

**Criterios de aceptación**

- `alembic upgrade head` crea las tablas, enums e índices sin errores; `alembic downgrade -1` los elimina por completo.
- Insertar `salary_min > salary_max` falla por la restricción `CHECK`.
- Insertar un historial con `from_stage = to_stage` falla.
- Al eliminar una postulación se eliminan sus registros de historial.

**Definición de terminado**

- Migración revisada y versionada en el repositorio.
- Prueba de integración que verifica las restricciones anteriores.
- PR aprobado con CI en verde.

**Ticket 2**
### T-02 · [Backend] Servicio y endpoints para cambiar la etapa de una postulación

| Campo | Valor |
|---|---|
| **Tipo** | Backend |
| **Historia** | HU-02 |
| **Prioridad** | Alta |
| **Estimación** | 3 puntos |
| **Dependencias** | T-01 |

**Descripción.** Implementar la regla de negocio de cambio de etapa en la capa de servicios y exponerla en la API JSON (`PATCH /api/v1/applications/{application_id}/stage`, sección 4) y en la web (`PATCH /applications/{application_id}/stage`, que devuelve un fragmento HTMX).

**Tareas**

1. En `modules/applications/service.py`, crear `change_stage(db, user, application_id, to_stage, note) -> bool`:
   - Busca la postulación filtrando por `application_id` y `user_id`; si no existe, lanza `ApplicationNotFound`.
   - Si `to_stage == application.current_stage`, no hace nada y devuelve `False`.
   - En otro caso, crea el registro de `StageHistory` y actualiza `current_stage`, `last_activity_at` y `updated_at` en una sola transacción, y devuelve `True`. Si `applied_at` está vacía y `to_stage` no es `saved`, `withdrawn` ni `no_response`, también le asigna la fecha de hoy (zona horaria local).
2. Crear el esquema Pydantic `StageChangeIn` (`to_stage: Stage`, `note: str | None` con máximo 500 caracteres) en `modules/applications/schemas.py`.
3. Crear el endpoint JSON en `modules/applications/api.py`: recibe el usuario actual de `core/dependencies.py`, llama al servicio y responde `200` con el detalle; traduce `ApplicationNotFound` a `404`.
4. Crear la ruta web en `modules/applications/web.py`, que lee `to_stage` y `note` como datos de formulario, no como JSON (sección 2.3). Con cabecera `HX-Request` responde `200` con el fragmento `partials/stage_block.html` (etapa e historial); sin HTMX, redirige (`303`) al detalle. Si los datos no son válidos, responde `422` con el mismo fragmento, la etapa actual sin cambios y el mensaje de error.
5. Registrar en logs el cambio (id de postulación, etapa anterior y nueva), sin datos personales.

**Criterios de aceptación**

- Cumple los criterios 2 a 5, 7 y 8 de HU-02.
- Una postulación de otro usuario devuelve 404.
- Una etapa fuera del enum devuelve 422.

**Definición de terminado**

- Pruebas unitarias del servicio (cambio válido, misma etapa, reapertura desde un cierre, paso de `saved` a `applied` con y sin fecha previa, salto de `saved` a `hr_interview`, descarte de `saved` a `withdrawn` sin fecha, postulación de otro usuario).
- Pruebas de integración de la API (200, 404, 422) y de la ruta web con datos de formulario (fragmento con HTMX, 303 sin HTMX, 422 con fragmento HTML).
- Endpoint visible en `/docs`.
- PR aprobado con CI en verde.

**Ticket 3**
### T-03 · [Frontend] Selector de etapa con HTMX en la lista y el detalle

| Campo | Valor |
|---|---|
| **Tipo** | Frontend |
| **Historia** | HU-02 |
| **Prioridad** | Alta |
| **Estimación** | 2 puntos |
| **Dependencias** | T-02 |

**Descripción.** Permitir cambiar la etapa desde la lista y desde el detalle sin recargar la página, mostrando el historial actualizado.

**Tareas**

1. Crear `partials/stage_select.html`: un `<select name="to_stage">` con las etiquetas en español de la sección 3.2, agrupadas en "En proceso" y "Cerrada" (cierres positivo y negativo), con la etapa actual preseleccionada.
2. Configurar HTMX en el selector:
   - `hx-patch="/applications/{id}/stage"`, `hx-trigger="change"`, `hx-target="#application-{id}-stage"`, `hx-swap="outerHTML"`.
   - Indicador de carga con `hx-indicator`.
3. En el detalle, añadir un campo de nota opcional que se envía junto al cambio (`hx-include`).
4. Crear `partials/stage_block.html` con la insignia de etapa (color por grupo: en proceso, cierre positivo y cierre negativo) y la línea de tiempo del historial.
5. Mostrar los errores:
   - Añadir a `base.html` la configuración `responseHandling` de la sección 2.3, para que HTMX inserte las respuestas `409` y `422`.
   - En un `422`, el fragmento recibido ya trae el mensaje y la etapa actual.
   - En los demás errores (evento `htmx:responseError`) y en los fallos de red (`htmx:sendError`), mostrar un mensaje en línea y devolver el selector a la etapa anterior.
6. Verificar el diseño responsive (móvil y escritorio) y la accesibilidad: `<label>` asociado al selector y foco visible.

**Criterios de aceptación**

- Al cambiar el selector, la etapa y el historial se actualizan sin recarga completa.
- La nota escrita aparece en el nuevo registro del historial.
- Si el servidor responde con error, el usuario ve un mensaje y el selector vuelve a la etapa anterior.
- Funciona en Chrome, Firefox y en un viewport móvil de 375 px.

**Definición de terminado**

- Prueba de integración que verifica que la respuesta HTMX contiene el fragmento esperado.
- Revisión manual documentada con capturas en el PR.
- PR aprobado con CI en verde.

---

## 7. Pull Requests

> Documenta 3 de las Pull Requests realizadas durante la ejecución del proyecto

**Pull Request 1**

**Pull Request 2**

**Pull Request 3**

