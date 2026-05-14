from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from wizard.generator import ProjectGenerator
from wizard.models import AIConfig, BackendConfig, CssConfig, DockerConfig, FrameworkVersionConfig, FrontendConfig, ProjectConfig, RuntimeConfig
from wizard.package_manager import detect_package_manager
from wizard.prompts import (
    ask_advanced_versions,
    ask_ai,
    ask_backend,
    ask_css,
    ask_docker,
    ask_existing_folder_action,
    ask_frontend,
    ask_install_dependencies,
    ask_package_manager,
    ask_project_basics,
    ask_version_mode,
    confirm_summary,
    show_summary,
    ask_database_configs,
)
from wizard.runtime_checker import build_runtime_selection
from wizard.validators import validate_project_name
from wizard.version_matrix import RECOMMENDED_FRAMEWORK_VERSIONS

app = typer.Typer(
    help="Generador interactivo y extensible de proyectos.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


@app.callback()
def main() -> None:
    """Project Wizard CLI."""


@app.command()
def create(
    name: str | None = typer.Option(None, "--name", help="Nombre del proyecto."),
    destination: str | None = typer.Option(None, "--destination", help="Carpeta destino."),
    description: str | None = typer.Option(None, "--description", help="Descripción corta."),
) -> None:
    try:
        config = _run_wizard(name=name, destination=destination, description=description)
    except KeyboardInterrupt:
        console.print("\n[yellow]Asistente cancelado por el usuario.[/yellow]")
        raise typer.Exit(code=1) from None

    if config is None:
        raise typer.Exit(code=1)

    ProjectGenerator().generate(config)
    console.print(Panel.fit(f"Proyecto generado en:\n{config.project_path}", title="Listo", border_style="green"))
    _print_final_instructions(config)


def _run_wizard(name: str | None, destination: str | None, description: str | None) -> ProjectConfig | None:
    project_name, destination_root, description_value = ask_project_basics(name, destination, description)
    valid, error = validate_project_name(project_name)
    if not valid:
        console.print(f"[red]{error}[/red]")
        return None

    project_dir = Path(destination_root) / project_name
    if project_dir.exists():
        action = ask_existing_folder_action(project_dir)
        if action == "Cancelar":
            return None
        if action == "Elegir otra carpeta":
            return _run_wizard(name, None, description)
        overwrite_existing_generated = action == "Sobrescribir únicamente archivos generados"
    else:
        overwrite_existing_generated = False

    ai_enabled, ai_provider, ai_custom = ask_ai()
    docker_enabled = ask_docker()
    databases = ask_database_configs()
    backend_language, backend_framework = ask_backend()
    frontend_enabled, frontend_framework = ask_frontend(backend_framework, backend_language)
    css_framework = ask_css()
    advanced_versions = ask_advanced_versions()

    backend_key = _normalize_framework_key(backend_framework)
    backend_version_mode, backend_custom_version = ask_version_mode(f"Framework seleccionado: {backend_framework}")
    backend_version = _resolve_version("backend", backend_key, backend_version_mode, backend_custom_version)

    frontend_version = None
    react_version = None
    vite_version = None
    frontend_version_mode = "recommended"
    if frontend_enabled and frontend_framework:
        frontend_version_mode, frontend_custom_version = ask_version_mode(f"Framework seleccionado: {frontend_framework}")
        frontend_key = _normalize_frontend_key(frontend_framework)
        frontend_version = _resolve_version("frontend", frontend_key, frontend_version_mode, frontend_custom_version)
        if frontend_framework == "React + Vite":
            react_version = _resolve_version("frontend", "react", "recommended", None)
            vite_version = _resolve_version("frontend", "vite", "recommended", None)

    css_version_mode, css_custom_version = ask_version_mode(f"Framework CSS seleccionado: {css_framework}")
    css_key = _normalize_css_key(css_framework)
    css_version = _resolve_version("css", css_key, css_version_mode, css_custom_version)

    runtime = _build_runtime_config(backend_language, frontend_enabled, docker_enabled)
    warnings = _collect_runtime_warnings(runtime)
    warnings.extend(_compatibility_warnings(backend_language, backend_framework, frontend_framework, css_framework, runtime))

    package_manager = None
    if backend_language in {"JavaScript", "TypeScript"} or frontend_enabled:
        package_manager = ask_package_manager()
        installed, version = detect_package_manager(package_manager)
        if not installed:
            warnings.append(f"Package manager {package_manager} no detectado. Usa npm o instálalo antes de instalar dependencias.")
            package_manager = "npm"
        else:
            warnings.append(f"Package manager seleccionado: {package_manager} {version}.")

    if advanced_versions:
        warnings.append("Modo avanzado de versiones activado.")

    config = ProjectConfig(
        project_name=project_name,
        destination_root=destination_root,
        description=description_value,
        project_path=str(project_dir),
        ai=AIConfig(enabled=ai_enabled, provider=ai_provider, custom_name=ai_custom),
        docker=DockerConfig(enabled=docker_enabled),
        databases=databases,
        backend=BackendConfig(enabled=True, language=backend_language, framework=backend_framework, version_mode=backend_version_mode, version=backend_version),
        frontend=FrontendConfig(enabled=frontend_enabled, framework=frontend_framework, version_mode=frontend_version_mode, version=frontend_version, react_version=react_version, vite_version=vite_version),
        css=CssConfig(framework=css_framework, version_mode=css_version_mode, version=css_version, extra_dependencies=_css_extra_dependencies(css_framework)),
        runtime=runtime,
        framework_versions=FrameworkVersionConfig(
            selections={
                "backend": {"versionMode": backend_version_mode, "version": backend_version},
                "frontend": {"versionMode": frontend_version_mode, "version": frontend_version},
                "css": {"versionMode": css_version_mode, "version": css_version},
            }
        ),
        package_manager=package_manager,
        install_dependencies=ask_install_dependencies(),
        overwrite_existing_generated=overwrite_existing_generated,
        warnings=warnings,
    )

    show_summary(config)
    decision = confirm_summary()
    if decision == "No, cancelar":
        return None
    if decision == "Volver a editar":
        return _run_wizard(name, destination, description)
    return config


def _build_runtime_config(backend_language: str, frontend_enabled: bool, docker_enabled: bool) -> RuntimeConfig:
    runtime = RuntimeConfig(
        python=build_runtime_selection("python"),
        git=build_runtime_selection("git"),
        winget=build_runtime_selection("winget"),
    )
    if backend_language in {"JavaScript", "TypeScript"} or frontend_enabled:
        runtime.node = build_runtime_selection("node")
        runtime.npm = build_runtime_selection("npm")
        runtime.pnpm = build_runtime_selection("pnpm")
        runtime.yarn = build_runtime_selection("yarn")
    if backend_language == "Python":
        runtime.python = build_runtime_selection("python")
    if backend_language == "PHP":
        runtime.php = build_runtime_selection("php")
        runtime.composer = build_runtime_selection("composer")
    if backend_language == ".NET":
        runtime.dotnet = build_runtime_selection("dotnet")
    if backend_language == "Java":
        runtime.java = build_runtime_selection("java")
        runtime.maven = build_runtime_selection("maven")
        runtime.gradle = build_runtime_selection("gradle")
    if backend_language == "Go":
        runtime.go = build_runtime_selection("go")
    if docker_enabled:
        runtime.docker = build_runtime_selection("docker")
        runtime.docker_compose = build_runtime_selection("docker_compose")
    return runtime


def _collect_runtime_warnings(runtime: RuntimeConfig) -> list[str]:
    warnings: list[str] = []
    runtime_data = runtime.__dict__
    for tool, selection in runtime_data.items():
        if selection is None:
            continue
        warnings.extend(selection.warnings)
    return warnings


def _resolve_version(section: str, key: str, mode: str, custom_version: str | None) -> str:
    if mode == "custom" and custom_version:
        return custom_version
    return RECOMMENDED_FRAMEWORK_VERSIONS[section][key]["recommended"]


def _normalize_framework_key(framework: str) -> str:
    mapping = {
        "Express": "express",
        "NestJS": "nestjs",
        "Fastify": "fastify",
        "AdonisJS": "adonisjs",
        "Node puro": "node-puro",
        "FastAPI": "fastapi",
        "Flask": "flask",
        "Django REST Framework": "django-rest-framework",
        "ASP.NET Core Web API": "aspnet-core-webapi",
        "Spring Boot": "spring-boot",
        "Laravel": "laravel",
        "Gin": "gin",
        "Fiber": "fiber",
        "Echo": "echo",
    }
    return mapping[framework]


def _normalize_frontend_key(framework: str) -> str:
    mapping = {
        "React + Vite": "vite",
        "React + Next.js": "nextjs",
        "Vue + Vite": "vue",
        "Angular": "angular",
        "SvelteKit": "sveltekit",
        "Vanilla JS": "vite",
        "Laravel Blade": "vite",
        "Laravel + Inertia + React": "react",
        "Razor Pages básico": "vite",
    }
    return mapping[framework]


def _normalize_css_key(framework: str) -> str:
    mapping = {
        "Tailwind CSS": "tailwindcss",
        "Bootstrap": "bootstrap",
        "Flowbite": "flowbite",
        "DaisyUI": "daisyui",
        "Material UI": "material-ui",
        "shadcn/ui": "shadcn-ui",
        "Bulma": "bulma",
        "Ninguno": "bootstrap",
    }
    return mapping[framework]


def _css_extra_dependencies(css_framework: str) -> list[str]:
    if css_framework == "Flowbite":
        return ["tailwindcss"]
    if css_framework == "DaisyUI":
        return ["tailwindcss"]
    if css_framework == "shadcn/ui":
        return ["tailwindcss"]
    return []


def _print_final_instructions(config: ProjectConfig) -> None:
    instructions = [
        f"- Revisa `project.config.json` en `{config.project_path}`.",
        "- Completa `.env.example` con valores locales.",
        "- Lee el `README.md` generado para próximos pasos.",
    ]
    if config.install_dependencies:
        instructions.append("- Elegiste instalación automática, pero esta versión base solo deja los comandos documentados en README.")
    console.print("\n".join(instructions))


def _compatibility_warnings(
    backend_language: str,
    backend_framework: str,
    frontend_framework: str | None,
    css_framework: str,
    runtime: RuntimeConfig,
) -> list[str]:
    warnings: list[str] = []
    if backend_framework in {"FastAPI", "Flask"} and runtime.python and runtime.python.selected_version:
        if runtime.python.minimum and runtime.python.selected_version.startswith("3.10"):
            warnings.append("Python 3.10 detectado. FastAPI y Flask en esta configuración esperan Python 3.11 o superior.")
    if backend_framework in {"Express", "NestJS", "Fastify"} and runtime.node and runtime.node.selected_version:
        node_major = int(runtime.node.selected_version.split(".")[0])
        if node_major < 22:
            warnings.append(f"Node.js detectado: {runtime.node.selected_version}. Recomendado para {backend_framework}: Node.js 22 o 24 LTS.")
        if node_major >= 26:
            warnings.append(f"Node.js {runtime.node.selected_version} detectado. Puede corresponder a una rama Current; se recomienda LTS.")
    if backend_framework == "Laravel" and runtime.php and runtime.php.selected_version:
        php_major_minor = ".".join(runtime.php.selected_version.split(".")[:2])
        if php_major_minor < "8.2":
            warnings.append("Laravel seleccionado con una versión de PHP menor a 8.2.")
    if frontend_framework == "React + Vite" and css_framework in {"Flowbite", "DaisyUI", "shadcn/ui"}:
        warnings.append(f"{css_framework} requiere Tailwind CSS. La configuración generada ya deja esa compatibilidad preparada.")
    return warnings
