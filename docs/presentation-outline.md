# Guion de presentación — Deficcitto (MealPrep)

**Duración objetivo:** 12 minutos 30 segundos (dentro del rango de 10–15 min).
**Formato:** 12 diapositivas. Cada integrante dispone de exactamente 2 minutos
30 segundos en total.

## Orden y tiempos

| # | Diapositiva | Presenta | Duración | Contenido / apoyo visual |
|---:|---|---|---:|---|
| 1 | Portada y propósito | Kat | 0:50 | Nombre, equipo, curso y objetivo de la presentación |
| 2 | Problema, propuesta y equipo | Kat | 0:50 | Necesidad que resuelve, público y responsabilidades |
| 3 | Arquitectura y herramientas | Cacho | 1:15 | Angular, Express, json-server, JWT, WebSocket y CI |
| 4 | Flujo funcional y API | Cacho | 1:15 | Registro, CRUD de planes, roles y eventos |
| 5 | Estrategia de pruebas | David | 1:15 | Unitarias Vitest/Pytest y metas de cobertura |
| 6 | Resultados de calidad | David | 1:15 | Linters, typecheck, cobertura y evidencia del pipeline |
| 7 | Integración y datos | Emma | 1:15 | Pytest contra API real, fixtures y escenarios cubiertos |
| 8 | Evidencia visual | Emma | 1:15 | Capturas reales y recorrido breve de las vistas |
| 9 | Prueba de sistema | Jorge | 0:50 | Behave, Selenium y Page Object Model |
| 10 | Demo del recorrido | Jorge | 0:50 | Landing → login → dashboard/planes |
| 11 | Hallazgos y siguientes pasos | Jorge | 0:50 | Resultado de ejecución, limitaciones y mejoras |
| 12 | Cierre y entrega | Kat | 0:50 | Síntesis, agradecimiento y entrega en Canvas |

## Guion por persona

### Kat — 2:30 (diapositivas 1, 2 y 12)

- **Diapositiva 1 · 0:50:** Saluda, presenta el proyecto y al equipo. Explica
  brevemente que es una aplicación académica para planificar comidas y probar
  calidad de software de extremo a extremo.
- **Diapositiva 2 · 0:50:** Resume el problema, la propuesta y cómo se distribuyó
  el trabajo entre cinco integrantes.
- **Diapositiva 12 · 0:50:** Cierra con el valor principal, agradece y confirma
  que se entregará el `.zip` junto con el enlace al repositorio en Canvas antes
  del miércoles a las 11:00 a. m.

### Cacho — 2:30 (diapositivas 3 y 4)

- **Diapositiva 3 · 1:15:** Presenta las capas Angular, Express/json-server y el
  stack de autenticación, tiempo real y automatización CI.
- **Diapositiva 4 · 1:15:** Explica un recorrido de API: autenticación JWT,
  creación/consulta de un plan, autorización por dueño y notificación WebSocket.

### David — 2:30 (diapositivas 5 y 6)

- **Diapositiva 5 · 1:15:** Explica qué cubren las pruebas unitarias de Vitest y
  Pytest y cómo se separan por responsabilidad.
- **Diapositiva 6 · 1:15:** Muestra los análisis estáticos y el control de
  regresión de cobertura; reporta únicamente los resultados confirmados al
  momento de presentar.

### Emma — 2:30 (diapositivas 7 y 8)

- **Diapositiva 7 · 1:15:** Describe la integración con la API real, las
  solicitudes verificadas y el aislamiento/restablecimiento de los datos.
- **Diapositiva 8 · 1:15:** Recorre capturas reales de la landing, autenticación,
  dashboard y detalle; enlaza cada imagen con el comportamiento observado.

### Jorge — 2:30 (diapositivas 9, 10 y 11)

- **Diapositiva 9 · 0:50:** Explica el enfoque BDD, Selenium y la separación de
  pasos, páginas y escenarios.
- **Diapositiva 10 · 0:50:** Ejecuta o reproduce el recorrido automatizado desde
  una ruta pública hasta la protección de una ruta privada.
- **Diapositiva 11 · 0:50:** Resume evidencia, limitaciones y siguientes pasos;
  distingue claramente entre lo que se probó y lo que queda pendiente.

## Checklist final para Canvas

- [ ] Confirmar que `main` contiene la versión final revisada.
- [ ] Descargar y verificar que el `.zip` incluye el repositorio y la
      documentación/mockups requeridos.
- [ ] Abrir el `.zip` y comprobar que no contiene `.env`, secretos ni datos locales
      sensibles.
- [ ] Adjuntar el `.zip` en la entrega de Canvas.
- [ ] Publicar un comentario con el enlace de GitHub al repositorio/PR final.
- [ ] Completar la entrega y el comentario **antes del miércoles a las 11:00 a. m.**
- [ ] Confirmar en Canvas que los dos elementos (archivo y enlace) quedaron
      registrados.
