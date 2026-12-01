# Guía de contribución

Esta guía define un flujo común para las contribuciones de Deficcitto/MealPrep.
El contrato de responsabilidades del equipo está en [PROJECT_SPEC.md](PROJECT_SPEC.md).

## Ramas y protección de `main`

- `main` es la rama protegida del equipo: no se permiten pushes directos. Los
  cambios entran mediante Pull Request con CI aprobado y al menos una aprobación
  de otra persona.
- Usa una rama breve y enfocada, creada desde `main` actualizado:
  - `feature/<tema>` para funcionalidad.
  - `test/<tema>` para pruebas y cobertura.
  - `docs/<tema>` para documentación, mockups y presentaciones.
  - `chore/<tema>` para mantenimiento, tooling y automatización.
- Mantén los cambios de una tarea en su rama y evita mezclar refactors o tareas no
  relacionadas.

## Commits

Usa [Conventional Commits](https://www.conventionalcommits.org/) con el formato:

```text
tipo(ámbito): descripción breve en imperativo
```

Tipos habituales: `feat`, `fix`, `test`, `docs`, `chore`, `refactor` y `ci`.
Ejemplos:

```text
docs(readme): completar apartados de la rúbrica
test(api): cubrir respuesta de autorización
feat(plans): agregar filtro de favoritos
```

Procura que cada commit sea pequeño y coherente, para que la revisión pueda
seguirlo con claridad.

## Validación local antes del Pull Request

Instala dependencias con `npm ci` y `pip install -r requirements.txt`. Antes de
abrir el PR, ejecuta las comprobaciones aplicables a tu cambio:

```bash
npm run lint:api
npm run typecheck
pylint --rcfile=.pylintrc scripts tests
npm run test:ci
pytest tests/unit/
python scripts/check_coverage.py --base .github/coverage-baseline.json --current coverage/MealPrep/coverage-summary.json
```

Para cambios de API, inicia `npm run api` en otra terminal y corre
`pytest tests/integration/`. Para cambios de interfaz o flujos de usuario,
mantén iniciados API y frontend (`npm start`) y ejecuta `behave`. Consulta los
prerrequisitos y variables en [README.md](README.md#5-cómo-correr-la-aplicación-y-las-pruebas).

Si una validación falla, corrige el problema o explica en el PR por qué no aplica;
no presentes una comprobación pendiente como exitosa.

## Pull Request y Code Review

1. Actualiza tu rama con `main` y resuelve conflictos localmente.
2. Abre un PR hacia `main`. Describe el objetivo, los cambios, las pruebas
   ejecutadas y cualquier limitación o captura útil.
3. Solicita como mínimo a la persona revisora indicada por la rotación. La persona
   autora debe responder comentarios y subir correcciones a la misma rama.
4. Espera la aprobación y que los checks de GitHub Actions terminen correctamente
   antes de fusionar. No te autoapruebes ni fusiones con checks fallidos.
5. Una vez fusionado, elimina la rama remota si ya no se necesita.

### Rotación de revisiones

La revisión se asigna a una persona distinta de quien implementó el cambio:

| Autor/a | Revisor/a |
|---|---|
| Kat | Cacho |
| Cacho | David |
| David | Emma |
| Emma | Jorge |
| Jorge | Kat |

Si la persona revisora está ausente o tiene un conflicto de interés, acuerda una
sustitución con el equipo y deja constancia en el PR.
