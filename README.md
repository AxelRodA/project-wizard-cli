# project-wizard-cli

CLI interactiva para Windows orientada a crear y configurar proyectos de desarrollo de forma consistente, extensible y segura.

## Requisitos

- Python 3.11 o superior
- Windows PowerShell
- Dependencias del CLI:

```powershell
python -m pip install --upgrade pip
pip install -e .
```

## Uso

Modo desarrollo:

```powershell
python main.py --help
python main.py create
python main.py create --name mi-proyecto
```

Después de empaquetar:

```powershell
project-wizard.exe --help
project-wizard.exe create
project-wizard.exe create --name mi-proyecto
```

## Qué genera

La herramienta produce:

- `README.md`
- `.env.example`
- `.gitignore`
- `project.config.json`
- archivos de IA según proveedor
- backend y frontend según la selección
- Docker y `docker-compose.yml` si aplica

## Combinaciones funcionales incluidas

1. Codex + Docker + PostgreSQL + FastAPI + React Vite + Tailwind CSS
2. Cursor + Docker + MongoDB + Redis + Express TypeScript + React Vite + Flowbite
3. Sin IA + sin Docker + SQLite + Flask + sin frontend
4. GitHub Copilot + Docker + MySQL + Laravel + Blade + Bootstrap

La arquitectura deja preparada la expansión para NestJS, Fastify, Django REST Framework, ASP.NET Core, Spring Boot, Go, Angular, Vue, Next.js y SvelteKit.

## Estructura

```text
project-wizard-cli/
  main.py
  pyproject.toml
  README.md
  .gitignore
  scripts/
    build-exe.ps1
  wizard/
    __init__.py
    cli.py
    prompts.py
    models.py
    generator.py
    validators.py
    constants.py
    version_matrix.py
    runtime_checker.py
    package_manager.py
    template_renderer.py
```

## Empaquetado a `.exe`

Instalación manual:

```powershell
python -m pip install --upgrade pip
pip install pyinstaller
pyinstaller --onefile --name project-wizard --add-data "wizard/templates;wizard/templates" main.py
```

Resultado esperado:

```text
dist/project-wizard.exe
```

Script incluido:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build-exe.ps1
```

## Diseño y seguridad

- No genera `.env` con secretos reales.
- No usa `latest`.
- No usa `*` como versión.
- No sobrescribe archivos existentes sin confirmación.
- No instala dependencias automáticamente sin permiso.
- No intenta actualizar herramientas sin confirmación.
- No elimina carpetas del usuario.

## Próximos pasos

- Añadir más plantillas backend/frontend
- Profundizar compatibilidad de versiones
- Integrar más ORMs, drivers y generadores
