# Reporte de Pruebas de Sistema (BDD + Selenium) — Deficcitto

**Responsable:** Jorge  
**Rama:** `test/system-bdd-selenium`  
**Stack de pruebas E2E:** Python + `behave` (Gherkin / BDD) + `selenium` (Chrome WebDriver) + Page Object Model (POM)  
**Calidad de código (Pylint):** `10.00/10` (`pylint --rcfile=.pylintrc scripts tests`)

---

## 1. Resumen de ejecución

| Métrica | Resultado |
| :--- | :---: |
| Features ejecutadas | 5 / 5 aprobadas |
| Escenarios ejecutados | 16 / 16 aprobados (0 fallos, 0 omitidos) |
| Pasos Gherkin ejecutados | 72 / 72 aprobados |
| Tiempo total (`E2E_HEADLESS=true`) | ~19.2 segundos |
| Uso de `time.sleep` fijos | 0 (100% esperas explícitas con `WebDriverWait`) |

---

## 2. Arquitectura Page Object Model (POM)

Todos los Page Objects heredan de `BasePage` (`tests/e2e/pages/base_page.py`) y encapsulan los localizadores reales de las vistas Angular junto con esperas explícitas:

- `tests/e2e/pages/login_page.py` (`LoginPage`): navegación a `/auth/login`, envío de credenciales, lectura de errores de validación en línea (`#email-error`, `#pw-error`), errores de API (`.auth-form__api-error`) y enlace hacia `/auth/register`.
- `tests/e2e/pages/register_page.py` (`RegisterPage`): navegación a `/auth/register`, llenado del formulario reactivo (nombre, correo, objetivo, contraseña, confirmación y aceptación de términos) y lectura de mensajes de validación.
- `tests/e2e/pages/dashboard_page.py` (`DashboardPage`): layout privado (saludo, insignia de rol, enlace Admin y cierre de sesión), navegación por pestañas (`#tab-resumen`, `#tab-crear`, `#tab-planes`, `#tab-compras`), creación de planes en `PlanBuilderComponent`, filtrado en `PlanListComponent`, acceso a `/admin/usuarios` y lectura de vista `/403`.
- `tests/e2e/pages/plan_detail_page.py` (`PlanDetailPage`): validación de `/dashboard/planes/:id` (título del plan, tabla de ingredientes/macros y sección `[data-testid="attachments-section"]`).

---

## 3. Matriz de Features y Escenarios ejecutados

| Feature | Archivo | Escenarios cubiertos | Tipo | Estado |
| :--- | :--- | :--- | :--- | :---: |
| Acceso inicial y protección de rutas | `tests/e2e/features/smoke.feature` | 1. La página principal carga correctamente (`/` contiene `Deficcitto`)<br>2. Visitante sin sesión redirigido de `/dashboard` a `/auth/login` | Smoke / Seguridad | Aprobado (2/2) |
| Autenticación de usuarios | `tests/e2e/features/authentication.feature` | 3. Inicio de sesión exitoso como `carlos@deficcitto.com`<br>4. Inicio de sesión fallido con contraseña incorrecta (`.auth-form__api-error`)<br>5–7. `Scenario Outline` de validación de campos (correo vacío, correo inválido y contraseña corta — 3 ejemplos)<br>8. Cierre de sesión limpia la sesión local y bloquea reingreso a `/dashboard` | Happy path / Error / Outline | Aprobado (6/6) |
| Registro de nuevos usuarios | `tests/e2e/features/registration.feature` | 9. Navegación desde `/auth/login` hacia `/auth/register`<br>10. Registro exitoso de usuario nuevo con correo único y acceso a `/dashboard`<br>11. Error de validación cuando las contraseñas no coinciden | Happy path / Error | Aprobado (3/3) |
| Gestión y consulta de planes | `tests/e2e/features/plans_management.feature` | 12. Navegación entre pestañas `#tab-crear` y `#tab-planes`<br>13. Creación de un plan único con descripción e ingrediente (`pollo`) y verificación en lista<br>14. Búsqueda del plan `Desayuno proteico` y validación de su vista de detalle (`/dashboard/planes/:id`) | Flujo funcional E2E | Aprobado (3/3) |
| Control de acceso por roles | `tests/e2e/features/roles_and_permissions.feature` | 15. Usuario estándar (`user`) no ve enlace Admin y recibe `/403` al visitar `/admin/usuarios`<br>16. Administrador (`admin`) ve enlace Admin, entra a `/admin/usuarios` y carga la tabla de usuarios | Seguridad / RBAC | Aprobado (2/2) |

---

## 4. Hallazgo detectado por las pruebas de sistema

Durante la ejecución del escenario de cierre de sesión en `authentication.feature`, Selenium detectó un defecto real en el ruteo del frontend:

- Al pulsar `button.logout-btn`, `AuthService.logout()` limpia correctamente la sesión en `localStorage` (impidiendo el acceso posterior a rutas privadas mediante `authGuard`).
- Sin embargo, la ruta padre de `PrivateLayoutComponent` en `src/app/app.routes.ts` declara `canDeactivate: [unsavedChangesGuard]` sin implementar `hasUnsavedChanges()`, produciendo `TypeError: component.hasUnsavedChanges is not a function` en consola y evitando la redirección inmediata a `/`.
- Dado que el alcance de esta rama se limita estrictamente a pruebas E2E (`tests/e2e/` y `docs/e2e-test-report.md`), el hallazgo se documenta aquí para seguimiento del equipo sin modificar `src/`.

---

## 5. Comandos de ejecución local

### 1. Levantar API y Frontend

```bash
# Terminal 1: restaurar base de datos semilla y levantar API + WebSocket en :3000
cp .env.example .env
npm run api:reset
npm run api

# Terminal 2: levantar frontend Angular en :4200 (requiere Node >= 22.22.3)
npm start
```

### 2. Ejecutar pruebas de sistema (BDD + Selenium)

```bash
# Modo headless (usado en GitHub Actions / CI)
E2E_HEADLESS=true behave

# Modo visible (recomendado para demostración en vivo)
E2E_HEADLESS=false behave
```

### 3. Validar análisis estático en Python

```bash
pylint --rcfile=.pylintrc scripts tests
```
