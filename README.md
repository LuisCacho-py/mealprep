# Deficcitto (MealPrep)

Deficcitto es una aplicación web para planificar comidas de acuerdo con objetivos
nutricionales. Permite calcular el gasto energético diario (TDEE), consultar y
crear planes de comida con sus macros, administrar favoritos y generar listas de
compras. La aplicación combina un cliente Angular con una API Express, autenticación
JWT y actualizaciones de planes en tiempo real.

> Proyecto académico de Pruebas de Software. El detalle del alcance y las
> responsabilidades iniciales está en [PROJECT_SPEC.md](PROJECT_SPEC.md).

## 1. Descripción

La aplicación cuenta con páginas públicas, inicio de sesión y registro, un área
privada para planes y listas, una calculadora TDEE, adjuntos por plan y una vista
administrativa de usuarios. Los planes se guardan mediante la API; el perfil y las
listas de compras se conservan localmente en el navegador.

| Integrante | Responsabilidad principal |
|---|---|
| Kat | Documentación, mockups, coordinación de revisiones y presentación |
| Emma | Pruebas de integración de la API y capturas reales de la aplicación |
| David | Ampliación de pruebas unitarias y cobertura |
| Jorge | Pruebas de sistema BDD con Selenium y Page Object Model |
| Cacho | DevOps, linters, GitHub Actions y verificación de cobertura |

## 2. Requerimientos

### Funcionales

- Permitir registro e inicio de sesión con correo y contraseña.
- Calcular una meta diaria de energía y macros a partir de los datos del usuario.
- Crear, consultar, editar, eliminar, buscar, ordenar y marcar como favoritos los
  planes de comida; generar listas de compras desde los planes.
- Restringir los planes a su propietario y permitir al rol administrador consultar
  todos los planes y usuarios.
- Adjuntar y descargar archivos permitidos en un plan.
- Notificar en tiempo real cambios de planes y mostrar estados de carga, error y
  ausencia de resultados.

### No funcionales

- Proteger rutas y operaciones de API mediante JWT, roles y autorización por dueño.
- Validar los formularios y mostrar mensajes de error comprensibles.
- Mantener una interfaz responsiva y accesible, con estados visibles de conexión.
- Separar responsabilidades entre frontend, servicios API y servidor, y permitir
  ejecutar los servicios localmente de forma reproducible.
- Automatizar análisis estático, pruebas unitarias, integración, sistema y control
  de regresiones de cobertura en GitHub Actions.

## 3. Herramientas utilizadas

| Herramienta | Uso |
|---|---|
| Angular 22 y TypeScript | Aplicación web, componentes standalone, señales y formularios reactivos |
| Express 4 | API REST, autenticación y middleware del servidor |
| json-server 0.17.4 | API REST de planes sobre una base de datos JSON local |
| Vitest | Pruebas unitarias de Angular y reporte de cobertura |
| Pytest | Pruebas unitarias e integración de Python |
| Behave | Especificaciones y ejecución BDD |
| Selenium | Automatización del navegador para pruebas de sistema |
| ESLint y TypeScript | Análisis de estilo para la API y comprobación de tipos Angular |
| Pylint | Análisis estático de scripts y pruebas Python |
| GitHub Actions | CI de linters, pruebas, cobertura e2e |
| WebSocket (`ws`) | Notificaciones en tiempo real de cambios en planes |

## 4. Dependencias y prerrequisitos

- **Node.js 22** y npm (el repositorio declara `npm@11.19.1` como package manager).
- **Python 3.12 o posterior** y pip.
- Google Chrome y un ChromeDriver compatible para Selenium. Selenium puede
  administrar el driver automáticamente en entornos compatibles.

Dependencias principales del cliente y API: Angular (`@angular/*`), TypeScript,
Express, `json-server`, `jsonwebtoken`, `bcryptjs`, `multer`, `ws`, `cors` y
`dotenv`. Para desarrollo y pruebas se usan Vitest, `@vitest/coverage-v8`,
`@angular/build`, ESLint y jsdom.

`requirements.txt` instala `pytest`, `pytest-cov`, `requests`,
`websocket-client`, `behave`, `selenium`, `pylint`, `black`, `isort` y
`pre-commit`.

## 5. Cómo correr la aplicación y las pruebas

### Instalación y configuración

Desde la raíz del repositorio:

```bash
npm ci
python -m venv .venv
```

Activa el entorno virtual y luego instala las dependencias Python:

```bash
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` y reemplaza `JWT_SECRET` por un secreto aleatorio propio de al menos
16 caracteres. Puedes generarlo con:

```bash
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
```

### Iniciar los servicios

Abre dos terminales en la raíz del proyecto:

```bash
# Terminal 1: API en http://localhost:3000
npm run api
```

```bash
# Terminal 2: frontend en http://localhost:4200
npm start
```

La API prepara `api/db.json` desde `api/db.seed.json` cuando hace falta. Para
restaurar la base de datos de ejemplo, detén la API y ejecuta `npm run api:reset`;
esto elimina los cambios locales a planes y cuentas.

### Cuentas de prueba

| Correo | Contraseña | Rol | Acceso |
|---|---|---|---|
| `admin@deficcitto.com` | `Admin1234` | Administrador | Todos los planes y `/admin/usuarios` |
| `carlos@deficcitto.com` | `Carlos1234` | Usuario | Sus planes de ejemplo |

### Linters y comprobación de tipos

```bash
npm run lint:api
npm run typecheck
pylint --rcfile=.pylintrc scripts tests
```

### Pruebas unitarias y control de cobertura

```bash
npm run test:ci
pytest tests/unit/
python scripts/check_coverage.py --base .github/coverage-baseline.json --current coverage/MealPrep/coverage-summary.json
```

`test:ci` genera el resumen JSON que consume el control de cobertura. El script
compara líneas, sentencias, funciones y ramas contra el baseline; falla si una
métrica disminuye.

### Pruebas de integración

Mantén la API ejecutándose en otra terminal con `npm run api` y ejecuta:

```bash
pytest tests/integration/
```

Si la API no está en `http://localhost:3000`, configura `API_BASE_URL` para la
terminal en la que corras Pytest.

### Pruebas BDD y Selenium

Con la API y Angular ejecutándose en terminales separadas, corre:

```bash
behave
```

Behave usa `tests/e2e/` (configurado en `behave.ini`) y abre Chrome en modo
headless por defecto. Opcionalmente, define `E2E_BASE_URL` para cambiar la URL del
frontend o `E2E_HEADLESS=false` para mostrar el navegador. Los escenarios fallidos
guardan capturas en `screenshots/`.

## 6. Cómo contribuir

Trabaja en una rama temática, mantén los cambios enfocados, ejecuta las
comprobaciones locales apropiadas y abre un Pull Request hacia `main` para revisión.
La rama `main` es la rama protegida del equipo: no se hacen pushes directos. Los
detalles de nombres de rama, Conventional Commits, comandos y rotación de
revisores están en [CONTRIBUTING.md](CONTRIBUTING.md).

## 7. Estructura general de archivos

Árbol de archivos versionados del repositorio (se omiten `.git` y dependencias
instaladas; los directorios con componentes repetitivos se agrupan por patrón):

```text
mealprep/
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── coverage-baseline.json
│   └── workflows/
│       ├── ci.yml
│       └── e2e.yml
├── .vscode/
│   ├── extensions.json
│   ├── launch.json
│   └── tasks.json
├── api/
│   ├── auth.cjs
│   ├── config.cjs
│   ├── db.seed.json
│   ├── files.cjs
│   ├── middleware.cjs
│   ├── prepare-db.cjs
│   ├── realtime.cjs
│   └── server.cjs
├── docs/
│   ├── e2e-test-report.md
│   ├── images/
│   │   ├── mockups/
│   │   │   ├── admin-users-mockup.svg
│   │   │   ├── dashboard-plans-mockup.svg
│   │   │   ├── landing-mockup.svg
│   │   │   ├── login-register-mockup.svg
│   │   │   └── plan-detail-mockup.svg
│   │   └── screenshots/
│   │       ├── 01-landing.png
│   │       ├── 02-login.png
│   │       ├── 03-registro.png
│   │       ├── 04-dashboard-resumen-tdee.png
│   │       ├── 05-lista-de-planes.png
│   │       ├── 06-crear-plan.png
│   │       ├── 07-detalle-de-plan-con-adjuntos.png
│   │       ├── 08-admin-usuarios.png
│   │       └── README.md
│   └── presentation-outline.md
├── scripts/
│   ├── __init__.py
│   └── check_coverage.py
├── src/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config/       # Tokens API_BASE_URL y WS_URL
│   │   │   ├── data/         # Catálogo de ingredientes
│   │   │   ├── errors/       # ApiError y normalización de errores
│   │   │   ├── guards/       # Autenticación, roles y cambios sin guardar
│   │   │   ├── interceptors/ # Token y errores HTTP
│   │   │   ├── models/       # Modelos compartidos
│   │   │   ├── services/     # Auth, planes, archivos, usuarios y tiempo real
│   │   │   ├── testing/      # Helpers de pruebas
│   │   │   └── validators/   # Validadores de planes y archivos
│   │   ├── features/
│   │   │   ├── admin/users/
│   │   │   ├── auth/login/
│   │   │   ├── auth/register/
│   │   │   ├── dashboard/
│   │   │   │   └── components/
│   │   │   │       ├── plan-builder/
│   │   │   │       ├── plan-detail/
│   │   │   │       ├── plan-edit/
│   │   │   │       ├── plan-list/
│   │   │   │       ├── shopping-list/
│   │   │   │       └── tdee-calculator/
│   │   │   ├── features-page/
│   │   │   ├── forbidden/
│   │   │   ├── how-it-works-page/
│   │   │   ├── landing/
│   │   │   ├── not-found/
│   │   │   └── testimonials-page/
│   │   ├── layouts/
│   │   │   ├── auth-layout/
│   │   │   ├── private-layout/
│   │   │   └── public-layout/
│   │   ├── shared/
│   │   │   ├── components/   # Estados, archivos, notificaciones y macros
│   │   │   └── directives/
│   │   ├── app.config.ts
│   │   ├── app.routes.ts
│   │   ├── app.spec.ts
│   │   └── app.ts
│   ├── environments/
│   │   ├── environment.development.ts
│   │   └── environment.ts
│   ├── index.html
│   ├── main.ts
│   └── styles.css
├── tests/
│   ├── e2e/
│   │   ├── features/
│   │   │   ├── authentication.feature
│   │   │   ├── plans_management.feature
│   │   │   ├── registration.feature
│   │   │   ├── roles_and_permissions.feature
│   │   │   └── smoke.feature
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── base_page.py
│   │   │   ├── dashboard_page.py
│   │   │   ├── login_page.py
│   │   │   ├── plan_detail_page.py
│   │   │   └── register_page.py
│   │   ├── steps/
│   │   │   ├── __init__.py
│   │   │   ├── auth_steps.py
│   │   │   ├── plans_steps.py
│   │   │   ├── roles_steps.py
│   │   │   └── smoke_steps.py
│   │   ├── __init__.py
│   │   └── environment.py
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_api_smoke.py
│   │   ├── test_auth_integration.py
│   │   ├── test_files_integration.py
│   │   ├── test_plans_crud_integration.py
│   │   ├── test_realtime_ws_integration.py
│   │   └── ws_client.py
│   ├── unit/
│   │   ├── __init__.py
│   │   └── test_check_coverage.py
│   └── __init__.py
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── .prettierrc
├── .pylintrc
├── angular.json
├── behave.ini
├── eslint.config.mjs
├── package-lock.json
├── package.json
├── PROJECT_SPEC.md
├── pytest.ini
├── README.md
├── requirements.txt
├── tsconfig.app.json
├── tsconfig.json
└── tsconfig.spec.json
```

Los archivos de ejecución `api/db.json`, `api/uploads/` y `.env` se generan
localmente y están ignorados por Git (al igual que `node_modules/` y `coverage/`).

## 8. Mockups e imágenes de las vistas

Los SVG son wireframes de referencia y las capturas PNG corresponden a la
aplicación corriendo en local (detalle de reproducción en
[docs/images/screenshots/README.md](docs/images/screenshots/README.md)).

### Comparativa de mockups y vistas principales

| Vista | Mockup (SVG) | Captura real (PNG) |
|---|---|---|
| Landing pública (`/`) | ![Mockup de landing](docs/images/mockups/landing-mockup.svg) | ![Captura de landing](docs/images/screenshots/01-landing.png) |
| Inicio de sesión (`/auth/login`) | ![Mockup de autenticación](docs/images/mockups/login-register-mockup.svg) | ![Captura de login](docs/images/screenshots/02-login.png) |
| Dashboard y lista de planes (`/dashboard`) | ![Mockup de dashboard y planes](docs/images/mockups/dashboard-plans-mockup.svg) | ![Captura de lista de planes](docs/images/screenshots/05-lista-de-planes.png) |
| Detalle de plan y adjuntos (`/dashboard/planes/:id`) | ![Mockup de detalle de plan](docs/images/mockups/plan-detail-mockup.svg) | ![Captura de detalle de plan](docs/images/screenshots/07-detalle-de-plan-con-adjuntos.png) |
| Gestión administrativa (`/admin/usuarios`) | ![Mockup de administración de usuarios](docs/images/mockups/admin-users-mockup.svg) | ![Captura de panel admin](docs/images/screenshots/08-admin-usuarios.png) |

### Vistas adicionales capturadas

| Vista | Captura real |
|---|---|
| Registro de cuenta (`/auth/register`) | ![Captura de registro](docs/images/screenshots/03-registro.png) |
| Dashboard — Resumen y calculadora TDEE (`/dashboard`) | ![Captura de dashboard resumen](docs/images/screenshots/04-dashboard-resumen-tdee.png) |
| Dashboard — Constructor de planes (`/dashboard`) | ![Captura de crear plan](docs/images/screenshots/06-crear-plan.png) |

## Referencia técnica: arquitectura y API

### Arquitectura

```text
Vistas Angular → servicios de dominio/señales → servicios HTTP → API Express
                                                        ├─ JWT y bcryptjs
                                                        ├─ json-server (/plans)
                                                        ├─ adjuntos (multer)
                                                        └─ WebSocket (ws)
```

Los componentes consumen servicios Angular; `PlansApiService` y
`FilesApiService` centralizan las peticiones HTTP, mientras `PlanService`
mantiene el estado reactivo de planes. Los interceptores agregan el JWT y
normalizan errores. `RealtimeService` recibe los eventos WebSocket; las escrituras
se hacen por HTTP.

La API usa Express 4 como servidor y monta json-server 0.17.4 para `/plans`.
Express implementa autenticación, permisos, archivos y el canal WebSocket. La
base local parte de `api/db.seed.json`; `npm run api:reset` la restaura.

### Endpoints principales

Todos los endpoints privados requieren `Authorization: Bearer <JWT>`.

| Método y ruta | Descripción |
|---|---|
| `POST /auth/register`, `POST /auth/login` | Registro e inicio; devuelven `{ token, user }` |
| `GET /auth/me` | Devuelve la identidad asociada al token |
| `GET /users` | Lista usuarios; solo administradores |
| `GET /plans` | Lista planes propios o todos para administración; admite `q`, `_page`, `_limit`, `_sort`, `_order`, `isFavorite` |
| `GET /plans/:id` | Consulta un plan; aplica autorización por dueño |
| `POST /plans`, `PUT /plans/:id`, `PATCH /plans/:id`, `DELETE /plans/:id` | Operaciones CRUD; el servidor fija y protege `ownerId` |
| `GET/POST /plans/:id/files` | Lista o sube un adjunto (`multipart/form-data`, campo `file`) |
| `GET/DELETE /plans/:id/files/:fileId` | Descarga o elimina un adjunto |

Los errores siguen el formato `{ "message": "...", "errors": { ... } }`. El listado
paginado devuelve `X-Total-Count`. Los adjuntos tienen límite predeterminado de
5 MB por archivo y se validan por tipo/contenido. WebSocket comparte el puerto de
la API (`ws://localhost:3000/?token=<JWT>`) y emite `plan:created`,
`plan:updated`, `plan:deleted`, `plan:file-added` y `plan:file-removed` al dueño
del plan y a administradores.

### Seguridad, datos y configuración

Las contraseñas se almacenan con bcryptjs y los JWT se firman con HS256. Un
usuario solo consulta y modifica sus planes; el administrador puede ver todos y
consultar `/users`. La aplicación maneja token, roles y sesión mediante guards e
interceptores. En esta versión el token se almacena en `localStorage`; no hay
refresh token ni revocación, por lo que este backend es para uso académico/local,
no una configuración de producción.

`.env.example` documenta `JWT_SECRET` (obligatorio, mínimo 16 caracteres),
`JWT_EXPIRES_IN` (por defecto `1h`), `PORT` (por defecto `3000`) y `WS_URL`
(referencia de WebSocket para el frontend). El servidor permite por defecto el
origen `http://localhost:4200`. `API_DELAY_MS` y `FILES_MAX_MB` son opciones
adicionales del servidor.

Para más detalle sobre modelos, autorización, límites y flujos de sesión, consulta
[PROJECT_SPEC.md](PROJECT_SPEC.md) y el código de `api/`.

---

Generado con [Angular CLI](https://github.com/angular/angular-cli) 22.2.4.
