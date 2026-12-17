> Detalla en esta sección los prompts principales utilizados durante la creación del proyecto, que justifiquen el uso de asistentes de código en todas las fases del ciclo de vida del desarrollo. Esperamos un máximo de 3 por sección, principalmente los de creación inicial o  los de corrección o adición de funcionalidades que consideres más relevantes.
Puedes añadir adicionalmente la conversación completa como link o archivo adjunto si así lo consideras


## Índice

1. [Descripción general del producto](#1-descripción-general-del-producto)
2. [Arquitectura del sistema](#2-arquitectura-del-sistema)
3. [Modelo de datos](#3-modelo-de-datos)
4. [Especificación de la API](#4-especificación-de-la-api)
5. [Historias de usuario](#5-historias-de-usuario)
6. [Tickets de trabajo](#6-tickets-de-trabajo)
7. [Pull requests](#7-pull-requests)

---

## 1. Descripción general del producto

**Prompt 1:** Definición inicial del producto

Rol: Product Owner (PO o PDO) especialista en RRHH y reclutamiento: haz la descripcion
para un proyecto nuevo llamado PostulaTrack. el poruyecto consiste en crear una aplicación
web para pernosas en busqueda de trabajo de diferentes perfiles como: recien egresados,
profesional que cambia de empleo, Persona desempleada, Persona en cambio de carrera, en el
cual puedan dar seguimiento a sus postulaciones y que sea capaz de registrar, Cambiar de
etapa, ver detalle, consultar seguimientos, ver métricas en caso de que exista tiempo
considerar Pegar el texto de una vacante y prellenar empresa y puesto y Guardar contactos
(reclutador, referido) por postulación, para esta aplicacione usaremos: Python, FastAPI,
Jinja2, HTMX, PostgreSQL preguntame que mas necesitas saber para definir el proyecto

**Prompt 2:** Criterio de éxito del MVP

- **Contexto:** el asistente detectó que faltaba el criterio de éxito y propuso uno de cuatro puntos. También propuso quitar de `CLAUDE.md` los pendientes ya resueltos.

> Sí, actualiza CLAUDE.md y agrega el criterio de éxito.

- **Resultado:** criterio de éxito del MVP en la sección 1.1 de `readme.md` y `CLAUDE.md` al día.

**Prompt 3:**

---

## 2. Arquitectura del Sistema

### **2.1. Diagrama de arquitectura:**

**Prompt 1:** el sistema constara de un Monolito modular en capas. Una sola aplicación FastAPI sirve las vistas HTML (renderizadas en servidor y con interactividad vía HTMX) y una API JSON. La lógica de negocio vive en una capa de servicios que comparten la web, la API y la CLI, así cada regla se implementa una sola vez. con  esta información crea el diagrama de arquitectura

**Prompt 2:**

**Prompt 3:**

### **2.2. Descripción de componentes principales:**

**Prompt 1:**

**Prompt 2:**

**Prompt 3:**

### **2.3. Descripción de alto nivel del proyecto y estructura de ficheros**

**Prompt 1:**

**Prompt 2:**

**Prompt 3:**

### **2.4. Infraestructura y despliegue**

**Prompt 1:** Elección del despliegue

- **Contexto:** el asistente comparó Render + Neon, todo en Render y todo en Railway. Como el MVP no tiene autenticación, propuso proteger el sitio publicado con una contraseña única (HTTP Basic).

> Acepto Render + Neon y la contraseña única.

- **Resultado:** diagrama de infraestructura, entornos, proceso de despliegue y variables de entorno.

**Prompt 2:**

**Prompt 3:**

### **2.5. Seguridad**

**Prompt 1:** Contraseña única del sitio

- **Prompt:** el mismo de la sección 2.4 (Prompt 1).
- **Resultado:** acceso protegido en producción y medidas contra inyección SQL, XSS, CSRF y exposición de secretos.

**Prompt 2:**

**Prompt 3:**

### **2.6. Tests**

**Prompt 1:** Plan de pruebas

- **Prompt:** el mismo de la sección 2.4 (Prompt 1). El asistente había propuesto redactar juntas las secciones 2.4, 2.5 y 2.6.
- **Resultado:** niveles de prueba y casos principales por historia.

**Prompt 2:**

**Prompt 3:**

---

### 3. Modelo de Datos

**Prompt 1:** Revisión de contradicciones (prompt principal)

- **Contexto:** la primera versión de las historias, el modelo, la API y los tickets tenía nombres, etapas y reglas que no coincidían entre sí.

> Quita la autenticación de la API y de los tickets, unifica nombres y etapas, añade los seguimientos y completa la descripción de las entidades. Puedes pedirle a tu asistente que cruce historias, modelo, API y tickets y te liste las contradicciones. No asumas nada, pregúntame ante cualquier duda.

- **Resultado:** el asistente listó las contradicciones y preguntó antes de editar. En el modelo, quedaron descritas las 6 entidades con sus columnas, restricciones, índices, relaciones y tipos enumerados.

**Prompt 2:** Convención de nombres

- **Contexto:** el asistente preguntó qué convención usar para las tablas y las llaves.

> A mí me gusta más IdNombreDeLaTabla, igualmente para las foráneas. Me gustan más las tablas en singular y en camelCase, pero ¿es válido el estándar en cuanto a las buenas prácticas?

- **Resultado:** tablas en singular y llaves con el nombre de la tabla, pero en `snake_case` (`application_id`), porque PostgreSQL convierte a minúsculas los nombres sin comillas.

**Prompt 3:** Posibles duplicados y fecha de publicación

- **Contexto:** el asistente planteó tres formas de tratar los duplicados. La opción B era avisar y dejar que el usuario confirme. También preguntó si guardar la fecha de publicación de la vacante.

> Elijo la B. Sí, agrega la fecha de publicación como opcional.

- **Resultado:** sin restricción `UNIQUE`, con aviso de posible duplicado en el servicio, y nueva columna opcional `posted_at`.

---

### 4. Especificación de la API

**Prompt 1:** Revisión de contradicciones

- **Prompt:** el mismo prompt principal de la sección 3 (Prompt 1).
- **Resultado:** API JSON en `/api/v1` sin autenticación de usuarios, con endpoints para listar postulaciones, ver el detalle y gestionar seguimientos.

**Prompt 2:**

**Prompt 3:**

---

### 5. Historias de Usuario

**Prompt 1:** Revisión de contradicciones

- **Prompt:** el mismo prompt principal de la sección 3 (Prompt 1).
- **Resultado:** nueva historia HU-03 (seguimientos y vencidos) y etapas con los mismos nombres en todas las historias.

**Prompt 2:** Varias vacantes en la misma empresa

- **Contexto:** el asistente propuso bloquear las postulaciones con la misma empresa, puesto y fecha.

> Considero que es posible aplicar a dos vacantes distintas de la misma empresa.

- **Resultado:** HU-01 avisa del posible duplicado y permite guardarlo si el usuario confirma.

**Prompt 3:** Etapa inicial al registrar

- **Contexto:** el asistente preguntó si una postulación puede registrarse como guardada, sin haber aplicado todavía.

> Sí, que pueda registrarse como saved. Habrá un select en el formulario de registro para seleccionar si es applied o saved.

- **Resultado:** criterio de HU-01 con el selector de etapa inicial. Después se acordó que la fecha de postulación queda vacía en `saved`.

---

### 6. Tickets de Trabajo

**Prompt 1:** Revisión de contradicciones

- **Prompt:** el mismo prompt principal de la sección 3 (Prompt 1).
- **Resultado:** T-01 a T-03 sin autenticación, con los nombres de tablas acordados y las rutas de archivos de la estructura modular.

**Prompt 2:**

**Prompt 3:**

---

### 7. Pull Requests

**Prompt 1:**

**Prompt 2:**

**Prompt 3:**
