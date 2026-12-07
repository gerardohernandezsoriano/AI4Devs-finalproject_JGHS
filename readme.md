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

**Alcance del MVP y fases posteriores:** el MVP es de un solo usuario y no incluye autenticación. La autenticación y el soporte multiusuario (módulo `auth`, sesión por cookie para la web y token Bearer para la API) quedan para una fase posterior. Mientras tanto, la privacidad de la información (N7) depende de que la aplicación se ejecute en local o en un servidor de uso personal. El diseño ya contempla esa fase: las tablas incluyen `user_id` y los servicios reciben el usuario actual, de modo que añadir `auth` no exigirá cambiar el modelo de datos ni las reglas de negocio.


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
> Documenta de manera precisa las instrucciones para instalar y poner en marcha el proyecto en local (librerías, backend, frontend, servidor, base de datos, migraciones y semillas de datos, etc.)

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
            CLI["CLI<br/>Comandos Typer<br/>seed, usuarios, exportar"]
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
| **Vistas HTML**       | Tablero por etapas, formularios, detalle, seguimientos y métricas. Devuelven páginas completas o fragmentos para HTMX. | Jinja2 + HTMX              |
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
│   │   ├── security.py            #   Hash de contraseñas, sesión, CSRF y token Bearer (post-MVP)
│   │   ├── dependencies.py        #   Dependencias de FastAPI (sesión de BD, usuario actual; en el MVP, el usuario único)
│   │   └── errors.py              #   Excepciones de negocio y su traducción a HTML, JSON o consola
│   ├── modules/                   # Un paquete por módulo de negocio
│   │   ├── auth/                  #   Inicio de sesión y emisión de tokens (post-MVP)
│   │   ├── applications/          #   Postulaciones y etapas
│   │   │   ├── web.py             #     Presentación: vistas HTML (tablero por etapas, formulario, detalle)
│   │   │   ├── api.py             #     Presentación: endpoints JSON /api/v1/applications
│   │   │   ├── service.py         #     Servicios: alta, edición y cambio de etapa
│   │   │   ├── stages.py          #     Servicios: máquina de estados (etapas y transiciones válidas)
│   │   │   ├── repository.py      #     Datos: consultas y escrituras
│   │   │   ├── models.py          #     Datos: modelos SQLAlchemy (applications, stage_history)
│   │   │   └── schemas.py         #     Esquemas Pydantic de entrada y salida
│   │   ├── follow_ups/            #   Seguimientos y cálculo de vencidos
│   │   │   ├── web.py · api.py · service.py · repository.py · models.py · schemas.py
│   │   │   └── cli.py             #     Comando `postulatrack followups` (terminal o cron)
│   │   ├── metrics/               #   Cálculo de métricas (lee datos vía servicios de otros módulos)
│   │   │   └── web.py · api.py · service.py · schemas.py
│   │   └── contacts/              #   Contactos por postulación (opcional)
│   ├── templates/                 # Plantillas Jinja2
│   │   ├── base.html              #   Layout común (carga HTMX y Chart.js)
│   │   ├── applications/          #   Páginas del módulo (tablero, detalle, formulario)
│   │   ├── follow_ups/
│   │   ├── metrics/
│   │   └── partials/              #   Fragmentos que devuelve HTMX (tarjeta, columna, historial, alertas)
│   ├── static/                    # CSS, iconos y el JS mínimo
│   └── seed.py                    # Datos de ejemplo para desarrollo y demo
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
| `app/core/` | Piezas transversales que usan todas las capas: configuración, conexión y transacciones de la base de datos, seguridad y manejo de errores. No contiene reglas de negocio. |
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

### **2.4. Infraestructura y despliegue**

> Detalla la infraestructura del proyecto, incluyendo un diagrama en el formato que creas conveniente, y explica el proceso de despliegue que se sigue

### **2.5. Seguridad**

> Enumera y describe las prácticas de seguridad principales que se han implementado en el proyecto, añadiendo ejemplos si procede

### **2.6. Tests**

> Describe brevemente algunos de los tests realizados

---

## 3. Modelo de Datos

### **3.1. Diagrama del modelo de datos:**
```mermaid
erDiagram
    USER ||--o{ APPLICATION : "tiene"
    USER ||--o{ CONTACT : "tiene"
    APPLICATION ||--o{ STAGE_HISTORY : "registra"
    APPLICATION ||--o{ FOLLOW_UP : "tiene"
    APPLICATION ||--o{ APPLICATION_CONTACT : "vincula"
    CONTACT ||--o{ APPLICATION_CONTACT : "vincula"

    USER {
        bigInt idUser PK
        varchar(100) name "NOT NULL"
        varchar(255) email UK "NOT NULL"
        varchar(255) password_hash "NOT NULL"
        user_profile profile "NOT NULL"
        timestamptz created_at "NOT NULL DEFAULT now()"
         timestamptz updated_at "NOT NULL DEFAULT now()"
    }

    APPLICATION {
        bigInt idApplication PK
        bigInt idUser FK "NOT NULL"
        varchar(150) company "NOT NULL"
        varchar(150) position "NOT NULL"
        varchar(500) job_url "NULL"
        job_source source "NOT NULL DEFAULT other"
        date applied_at "NOT NULL"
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

    STAGE_HISTORY {
        BigInt idStageHistory PK
        bigInt idApplication FK "NOT NULL ON DELETE CASCADE"
        stage from_stage "NULL"
        stage to_stage "NOT NULL"
        varchar(500) note "NULL"
        timestamptz changed_at "NOT NULL DEFAULT now()"
    }

    FOLLOW_UP {
        BigInt idFollowUP PK
        BigInt idApplication FK "NOT NULL ON DELETE CASCADE"
        follow_up_type type "NOT NULL"
        timestamptz occurred_at "NOT NULL"
        text description "NOT NULL"
        varchar(255) next_action "NULL"
        date next_action_due "NULL"
        boolean completed "NOT NULL DEFAULT false"
        timestamptz created_at "NOT NULL DEFAULT now()"
    }

    CONTACT {
        BigInt id PK
        BigInt idUser FK "NOT NULL"
        varchar(150) name "NOT NULL"
        contact_type contact_type "NOT NULL"
        varchar(150) company "NULL"
        varchar(255) email "NULL"
        varchar(30) phone "NULL"
        varchar(500) linkedin_url "NULL"
        text notes "NULL"
    }

    APPLICATION_CONTACT {
        BigInt idApplication PK,FK "ON DELETE CASCADE"
        BigInt idContact PK,FK "ON DELETE CASCADE"
    }
```

  



### **3.2. Descripción de entidades principales:**

> Recuerda incluir el máximo detalle de cada entidad, como el nombre y tipo de cada atributo, descripción breve si procede, claves primarias y foráneas, relaciones y tipo de relación, restricciones (unique, not null…), etc.

---

## 4. Especificación de la API

```yaml
openapi: 3.1.0
info:
  title: PostulaTrack
  version: 0.1.0
  description: Endpoints principales de PostulaTrack. Responden HTML para HTMX.
servers:
  - url: http://localhost:8000
components:
  securitySchemes:
    sessionCookie:
      type: apiKey
      in: cookie
      name: session
  parameters:
    CsrfToken:
      name: X-CSRF-Token
      in: header
      required: true
      schema: { type: string }
    HxRequest:
      name: HX-Request
      in: header
      required: false
      schema: { type: string, enum: ["true"] }
  schemas:
    Stage:
      type: string
      enum: [saved, applied, in_review, hr_interview, technical_interview,
             assessment, offer, hired, rejected, withdrawn, no_response]
security:
  - sessionCookie: []

paths:
  /applications:
    post:
      summary: Registrar una postulación
      parameters:
        - $ref: '#/components/parameters/CsrfToken'
        - $ref: '#/components/parameters/HxRequest'
      requestBody:
        required: true
        content:
          application/x-www-form-urlencoded:
            schema:
              type: object
              required: [company, position, applied_at]
              properties:
                company:     { type: string, maxLength: 150 }
                position:    { type: string, maxLength: 150 }
                applied_at:  { type: string, format: date }
                job_url:     { type: string, format: uri, maxLength: 500 }
                source:      { type: string, enum: [linkedin, occ, indeed, company_site, referral, other] }
                work_mode:   { type: string, enum: [remote, hybrid, onsite] }
                location:    { type: string, maxLength: 150 }
                salary_min:  { type: number, minimum: 0 }
                salary_max:  { type: number, minimum: 0 }
                priority:    { type: string, enum: [low, medium, high], default: medium }
                initial_stage:
                  type: string
                  enum: [saved, applied]
                  default: applied
                notes:       { type: string }
      responses:
        '201':
          description: Postulación creada. Devuelve el fragmento de la fila para insertarla en la lista.
          content:
            text/html: {}
        '303':
          description: Sin HTMX, redirige al detalle de la postulación creada.
        '401':
          description: Sin sesión activa.
        '422':
          description: Datos inválidos. Devuelve el formulario con los mensajes de error.
          content:
            text/html: {}

  /applications/{application_id}/stage:
    patch:
      summary: Cambiar la etapa de una postulación
      parameters:
        - name: application_id
          in: path
          required: true
          schema: { type: integer }
        - $ref: '#/components/parameters/CsrfToken'
        - $ref: '#/components/parameters/HxRequest'
      requestBody:
        required: true
        content:
          application/x-www-form-urlencoded:
            schema:
              type: object
              required: [to_stage]
              properties:
                to_stage: { $ref: '#/components/schemas/Stage' }
                note:     { type: string, maxLength: 500 }
      responses:
        '200':
          description: Etapa actualizada (o sin cambios si es la misma). Devuelve el fragmento con la etapa e historial actualizados.
          content:
            text/html: {}
        '401':
          description: Sin sesión activa.
        '404':
          description: La postulación no existe o no pertenece al usuario.
        '422':
          description: Etapa inválida.

  /metrics:
    get:
      summary: Panel de métricas del usuario
      parameters:
        - name: date_from
          in: query
          schema: { type: string, format: date }
        - name: date_to
          in: query
          schema: { type: string, format: date }
        - $ref: '#/components/parameters/HxRequest'
      responses:
        '200':
          description: Página de métricas, o solo el contenedor de métricas si es una petición HTMX (al cambiar el filtro de fechas).
          content:
            text/html: {}
        '401':
          description: Sin sesión activa.
```

---

## 5. Historias de Usuario

> 

**Historia de Usuario 1**
**HU-01: Registrar postulación** · Prioridad: Alta
Como persona en búsqueda de empleo, quiero registrar una postulación con empresa, puesto, link y fecha para tener todas mis postulaciones centralizadas.

- **Dado** el formulario de alta, **cuando** envío empresa y puesto válidos, **entonces** la postulación se guarda en estado `APLICADO` y aparece en esa columna del tablero.
- **Dado** que falta la empresa o el puesto, **cuando** envío el formulario, **entonces** veo un error de validación y no se guarda nada.
- **Dado** que ya existe la misma empresa, puesto y fecha, **cuando** intento registrarla de nuevo, **entonces** se rechaza con un aviso de duplicado.

**Historia de Usuario 2**
**HU-02 · Cambiar la etapa de una postulación**

> **Como** persona en búsqueda de empleo,
> **quiero** cambiar la etapa de una postulación cuando el proceso avanza o se cierra,
> **para** saber siempre en qué punto está cada proceso y tener su historial.

- **Prioridad:** Alta (MVP) · 
- **Dependencias:** HU-01

**Criterios de aceptación**

1. **Dado** que veo mi lista o el detalle de una postulación, **cuando** elijo una etapa nueva en el selector, **entonces** la etapa se actualiza sin recargar la página.
2. **Dado** cualquier etapa actual, **cuando** elijo cualquier otra etapa o estado de cierre (Rechazado, Retirado, Sin respuesta), **entonces** el cambio se permite (avanzar, saltar, retroceder o reabrir).
3. **Dado** un cambio de etapa, **cuando** se guarda, **entonces** se crea un registro de historial con etapa anterior, etapa nueva, fecha y hora, y la nota opcional que escribí.
4. **Dado** que elijo la misma etapa actual, **cuando** se envía, **entonces** no se crea ningún registro de historial.
5. **Dado** un cambio de etapa, **cuando** se guarda, **entonces** se actualiza la fecha de última actividad de la postulación.
6. **Dado** que abro el detalle, **entonces** veo el historial completo en orden cronológico inverso.

**Historia de Usuario 3**
HU-05: Métricas · Prioridad: Media Como persona en búsqueda de empleo, quiero ver métricas básicas (total, tasa de respuesta, entrevistas, ofertas) para evaluar si mi estrategia de búsqueda funciona.

Dado un conjunto conocido de postulaciones, cuando abro el panel, entonces cada métrica coincide con su definición en la sección 4.7.
Dado que no hay postulaciones, cuando abro el panel, entonces todas las métricas valen 0 o están vacías, sin errores.
Dado una postulación que pasó por ENTREVISTA y terminó en RECHAZADO, cuando calculo las entrevistas, entonces sí cuenta.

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
| **Dependencias** | Proyecto base con conexión a PostgreSQL y modelo `users` creado |

**Descripción.** Crear los modelos SQLAlchemy y la migración de Alembic para las tablas `applications` y `stage_history` y los enums asociados, según la sección 3.

**Tareas**

1. Definir los enums `job_source`, `work_mode`, `priority` y `stage` como `enum.StrEnum` de Python y tipos `ENUM` de PostgreSQL.
2. Crear el modelo `Application` con todas las columnas, valores por defecto y restricciones `CHECK` de salario.
3. Crear el modelo `StageHistory` con FK `ON DELETE CASCADE` y `CHECK (from_stage IS DISTINCT FROM to_stage)`.
4. Definir relaciones: `User.applications`, `Application.stage_history` (ordenada por `changed_at` desc).
5. Crear índices `(user_id, current_stage)`, `(user_id, last_activity_at)` y `(application_id, changed_at)`.
6. Generar la migración con `alembic revision --autogenerate`, revisarla a mano e incluir la creación y eliminación de los enums en `upgrade`/`downgrade`.
7. Añadir a `seed.py` 10 postulaciones de ejemplo en distintas etapas con su historial.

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
### T-02 · [Backend] Servicio y endpoint para cambiar la etapa de una postulación

| Campo | Valor |
|---|---|
| **Tipo** | Backend |
| **Historia** | HU-02 |
| **Prioridad** | Alta |
| **Estimación** | 3 puntos |
| **Dependencias** | T-01; autenticación (HU-00) |

**Descripción.** Implementar la regla de negocio de cambio de etapa y el endpoint `PATCH /applications/{application_id}/stage` descrito en la sección 4.

**Tareas**

1. Crear `services/stages.py` con `change_stage(db, application, to_stage, note) -> bool`:
   - Si `to_stage == application.current_stage`, no hace nada y devuelve `False`.
   - En otro caso, crea el registro de `StageHistory`, actualiza `current_stage`, `last_activity_at` y `updated_at` en una sola transacción y devuelve `True`.
2. Crear el esquema Pydantic `StageChangeIn` (`to_stage: Stage`, `note: str | None` con máximo 500 caracteres).
3. Crear el endpoint en `routers/applications.py`:
   - Requiere usuario autenticado y token CSRF válido.
   - Busca la postulación filtrando por `id` y `user_id`; si no existe, responde 404.
   - Llama al servicio y responde `200` con el fragmento `partials/stage_block.html` (etapa e historial).
   - Si falta HTMX, redirige (`303`) al detalle.
4. Registrar en logs el cambio (id de postulación, etapa anterior y nueva), sin datos personales.

**Criterios de aceptación**

- Cumple los criterios 2 a 5 de HU-02.
- Una postulación de otro usuario devuelve 404.
- Una etapa fuera del enum devuelve 422.
- Sin sesión devuelve 401 o redirige al inicio de sesión.

**Definición de terminado**

- Pruebas unitarias del servicio (cambio válido, misma etapa, reapertura desde estado final).
- Pruebas de integración del endpoint (200, 404, 422, 401).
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

1. Crear `partials/stage_select.html`: un `<select name="to_stage">` con las etapas en español agrupadas en "En proceso" y "Cerrada", con la etapa actual preseleccionada.
2. Configurar HTMX en el selector:
   - `hx-patch="/applications/{id}/stage"`, `hx-trigger="change"`, `hx-target="#application-{id}-stage"`, `hx-swap="outerHTML"`.
   - Indicador de carga con `hx-indicator`.
3. En el detalle, añadir un campo de nota opcional que se envía junto al cambio (`hx-include`).
4. Crear `partials/stage_block.html` con la insignia de etapa (color por grupo: proceso, oferta/contratado, cierre) y la línea de tiempo del historial.
5. Incluir el token CSRF para HTMX en `base.html` mediante `hx-headers`.
6. Mostrar un mensaje de error en línea si la respuesta es 4xx/5xx (evento `htmx:responseError`).
7. Verificar el diseño responsive (móvil y escritorio) y la accesibilidad: `<label>` asociado al selector y foco visible.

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

