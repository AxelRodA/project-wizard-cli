from __future__ import annotations

from pathlib import Path

import questionary
from rich.console import Console

from wizard.constants import (
    AI_PROVIDERS,
    BACKEND_LANGUAGES,
    CSS_FRAMEWORKS,
    DATABASE_TYPES,
    DOTNET_FRONTEND_OPTIONS,
    EXISTING_FOLDER_CHOICES,
    FIREBASE_TYPES,
    FRONTEND_OPTIONS,
    LARAVEL_FRONTEND_OPTIONS,
    NODE_PACKAGE_MANAGERS,
    NOSQL_ENGINES,
    REDIS_USAGES,
    SQL_ENGINES,
    VERSION_MODE_CHOICES,
)
from wizard.models import DatabaseConfig, ProjectConfig
from wizard.validators import (
    validate_destination,
    validate_port,
    validate_project_name,
    validate_semver_input,
    validate_unique_database_name,
)

console = Console()


def ask_text(message: str, default: str | None = None, validator=None) -> str:
    while True:
        value = questionary.text(message, default=default or "").ask()
        if value is None:
            raise KeyboardInterrupt()
        value = value.strip()
        if validator:
            valid, error = validator(value)
            if not valid:
                console.print(f"[red]{error}[/red]")
                continue
        return value


def ask_confirm(message: str, default: bool = True) -> bool:
    value = questionary.confirm(message, default=default).ask()
    if value is None:
        raise KeyboardInterrupt()
    return value


def ask_select(message: str, choices: list[str], default: str | None = None) -> str:
    value = questionary.select(message, choices=choices, default=default).ask()
    if value is None:
        raise KeyboardInterrupt()
    return value


def ask_project_basics(name: str | None = None, destination: str | None = None, description: str | None = None) -> tuple[str, str, str]:
    project_name = name or ask_text("Nombre del proyecto:", validator=validate_project_name)
    dest = destination or ask_text("Carpeta destino:", default=str(Path.cwd()), validator=validate_destination)
    desc = description or ask_text("Descripción corta del proyecto:")
    return project_name, dest, desc


def ask_ai() -> tuple[bool, str | None, str | None]:
    enabled = ask_confirm("¿Quieres configurar el proyecto con ayuda de IA?", default=True)
    if not enabled:
        return False, None, None
    provider = ask_select("¿Qué IA quieres usar?", AI_PROVIDERS)
    custom_name = ask_text("Nombre de la IA:") if provider == "Otro" else None
    return True, provider, custom_name


def ask_docker() -> bool:
    return ask_confirm("¿El proyecto usará Docker?", default=True)


def ask_database_count() -> int:
    return int(ask_select("¿Cuántas bases de datos usará el proyecto?", ["0", "1", "2", "3"]))


def ask_database_configs() -> list[DatabaseConfig]:
    count = ask_database_count()
    databases: list[DatabaseConfig] = []
    existing_names: set[str] = set()
    for index in range(count):
        console.print(f"[bold]Configurando base de datos {index + 1}[/bold]")
        db_type = ask_select("Tipo de base de datos:", DATABASE_TYPES)
        engine = ask_select("Motor SQL:" if db_type == "SQL" else "Motor NoSQL:", SQL_ENGINES if db_type == "SQL" else NOSQL_ENGINES)
        name = ask_text(
            "Nombre lógico:",
            validator=lambda value: validate_unique_database_name(existing_names, value),
        )
        existing_names.add(name)
        databases.append(_build_database_config(db_type, engine, name))
    return databases


def _build_database_config(db_type: str, engine: str, name: str) -> DatabaseConfig:
    if engine == "SQLite":
        sqlite_path = ask_text("Ruta del archivo .db:", default="./data/app.db")
        create_data_dir = ask_confirm("¿Debe crear carpeta /data?", default=True)
        return DatabaseConfig(
            type=db_type,
            engine=engine,
            name=name,
            sqlite_path=sqlite_path,
            create_data_dir=create_data_dir,
            connection_variable="SQLITE_PATH",
        )

    if engine == "Firebase Realtime Database / Firestore":
        firebase_type = ask_select("Tipo:", FIREBASE_TYPES)
        return DatabaseConfig(type=db_type, engine=engine, name=name, firebase_type=firebase_type)

    if engine == "Amazon DynamoDB":
        region = ask_text("Región:", default="us-east-1")
        table_name = ask_text("Nombre de tabla:")
        local_endpoint = ask_text("Endpoint local opcional:", default="")
        return DatabaseConfig(
            type=db_type,
            engine=engine,
            name=name,
            region=region,
            table_name=table_name,
            local_endpoint=local_endpoint or None,
        )

    host = ask_text("Host:", default=_default_host_for_engine(engine))
    port = int(ask_text("Puerto:", default=str(_default_port_for_engine(engine)), validator=validate_port))
    username = ask_text("Usuario:", default="app_user") if engine != "Redis" else None
    password_placeholder = ask_text("Password placeholder:", default="change_me")
    database_name = ask_text("Nombre de base de datos:", default="app_db") if engine not in {"Redis"} else None
    docker_enabled = ask_confirm("¿Se ejecutará en Docker?", default=engine in {"PostgreSQL", "MySQL", "MongoDB", "Redis"})
    include_in_env = ask_confirm("¿Debe agregarse al .env.example?", default=True)
    include_in_compose = ask_confirm("¿Debe agregarse al docker-compose.yml?", default=docker_enabled)

    connection_variable = _default_connection_variable(engine)
    usage = ask_select("Uso esperado:", REDIS_USAGES) if engine == "Redis" else None

    return DatabaseConfig(
        type=db_type,
        engine=engine,
        name=name,
        host=host,
        port=port,
        username=username,
        password_placeholder=password_placeholder,
        database_name=database_name,
        docker_enabled=docker_enabled,
        include_in_env=include_in_env,
        include_in_compose=include_in_compose,
        connection_variable=connection_variable,
        usage=usage,
    )


def ask_backend() -> tuple[str, str]:
    language = ask_select("Lenguaje del backend:", list(BACKEND_LANGUAGES))
    framework = ask_select("Framework backend:", BACKEND_LANGUAGES[language])
    return language, framework


def ask_frontend(backend_framework: str, backend_language: str) -> tuple[bool, str | None]:
    enabled = ask_confirm("¿Quieres crear frontend?", default=backend_framework != "Flask")
    if not enabled:
        return False, None
    if backend_framework == "Laravel":
        return True, ask_select("Selecciona frontend:", LARAVEL_FRONTEND_OPTIONS)
    if backend_language == ".NET":
        return True, ask_select("Selecciona frontend:", DOTNET_FRONTEND_OPTIONS)
    return True, ask_select("Selecciona frontend:", FRONTEND_OPTIONS)


def ask_css() -> str:
    return ask_select("Framework CSS / UI:", CSS_FRAMEWORKS)


def ask_version_mode(label: str) -> tuple[str, str | None]:
    choice = ask_select(f"{label}: ¿Qué versión quieres usar?", VERSION_MODE_CHOICES)
    if choice == "Estable recomendada":
        return "recommended", None
    custom = ask_text("Escribe la versión que quieres usar:", validator=validate_semver_input)
    return "custom", custom


def ask_advanced_versions() -> bool:
    return ask_confirm("¿Quieres configurar versiones avanzadas?", default=False)


def ask_install_dependencies() -> bool:
    return ask_confirm("¿Quieres instalar dependencias automáticamente?", default=False)


def ask_package_manager() -> str:
    return ask_select("¿Qué package manager quieres usar?", NODE_PACKAGE_MANAGERS, default="npm")


def ask_existing_folder_action(project_path: Path) -> str:
    console.print(f"[yellow]La carpeta ya existe:[/yellow] {project_path}")
    return ask_select("¿Qué deseas hacer?", EXISTING_FOLDER_CHOICES)


def show_summary(config: ProjectConfig) -> None:
    console.print("\n[bold green]Resumen del proyecto[/bold green]")
    console.print(f"Nombre: {config.project_name}")
    console.print(f"Descripción: {config.description}")
    console.print(f"IA: {config.ai.provider if config.ai.enabled else 'No'}")
    console.print(f"Docker: {'Sí' if config.docker.enabled else 'No'}")
    console.print(
        f"Backend: {config.backend.language or 'No'} + {config.backend.framework or 'No'} {config.backend.version or ''}".strip()
    )
    console.print(f"Frontend: {config.frontend.framework if config.frontend.enabled else 'No'}")
    console.print(f"CSS: {config.css.framework}")
    if config.databases:
        for database in config.databases:
            console.print(f"- DB: {database.engine} ({database.name})")
    if config.warnings:
        console.print("[yellow]Advertencias:[/yellow]")
        for warning in config.warnings:
            console.print(f"- {warning}")


def confirm_summary() -> str:
    return ask_select("¿Crear proyecto con esta configuración?", ["Sí", "No, cancelar", "Volver a editar"])


def _default_port_for_engine(engine: str) -> int:
    return {
        "PostgreSQL": 5432,
        "MySQL": 3306,
        "MariaDB": 3306,
        "SQL Server": 1433,
        "Oracle": 1521,
        "MongoDB": 27017,
        "Redis": 6379,
    }.get(engine, 0)


def _default_host_for_engine(engine: str) -> str:
    return {
        "PostgreSQL": "localhost",
        "MySQL": "localhost",
        "MariaDB": "localhost",
        "SQL Server": "localhost",
        "Oracle": "localhost",
        "MongoDB": "localhost",
        "Redis": "localhost",
    }.get(engine, "localhost")


def _default_connection_variable(engine: str) -> str:
    return {
        "PostgreSQL": "DATABASE_URL",
        "MySQL": "DATABASE_URL",
        "MariaDB": "DATABASE_URL",
        "SQL Server": "DATABASE_URL",
        "Oracle": "DATABASE_URL",
        "MongoDB": "MONGO_URL",
        "Redis": "REDIS_URL",
    }.get(engine, "DATABASE_URL")
