# Capturas reales de las vistas

Capturas de la aplicacion corriendo en local (`npm run api` + `npm start`), tomadas
contra la base recien restaurada con `npm run api:reset`, para que solo aparezcan los
dos usuarios semilla y los 12 planes del seed.

Resolucion 1440x900. Las vistas publicas y la de detalle van a pagina completa.

| Archivo | Vista | Ruta | Sesion |
| :--- | :--- | :--- | :--- |
| `01-landing.png` | Portada publica | `/` | sin sesion |
| `02-login.png` | Inicio de sesion | `/auth/login` | sin sesion |
| `03-registro.png` | Registro de cuenta | `/auth/register` | sin sesion |
| `04-dashboard-resumen-tdee.png` | Resumen y calculo de TDEE/macros | `/dashboard` (pestana Resumen) | `carlos@deficcitto.com` |
| `05-lista-de-planes.png` | Lista de planes con buscador | `/dashboard` (pestana Mis planes) | `carlos@deficcitto.com` |
| `06-crear-plan.png` | Constructor de plan | `/dashboard` (pestana Crear plan) | `carlos@deficcitto.com` |
| `07-detalle-de-plan-con-adjuntos.png` | Detalle del plan con la seccion de adjuntos | `/dashboard/planes/plan-001` | `carlos@deficcitto.com` |
| `08-admin-usuarios.png` | Panel de gestion de usuarios | `/admin/usuarios` | `admin@deficcitto.com` |

## Como reproducirlas

```bash
cp .env.example .env
npm run api:reset
npm run api        # terminal 1, http://localhost:3000
npm start          # terminal 2, http://localhost:4200
```

Entrar con las credenciales semilla de `PROJECT_SPEC.md` y recorrer las rutas de la
tabla. Para que `07` muestre la seccion de adjuntos con contenido, subir un archivo
al plan `plan-001` desde la propia vista de detalle.

## Nota sobre la miniatura de `07`

El adjunto aparece listado con su nombre, tipo, tamano y los botones de descarga y
borrado, pero la miniatura sale rota. No es la captura: la plantilla apunta el `<img>`
directo a `GET /plans/:id/files/:fileId`, que responde `401` sin el encabezado
`Authorization`, y una etiqueta `<img>` no puede enviarlo. Esta reportado en la
descripcion del PR de esta rama.
