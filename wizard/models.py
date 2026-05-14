from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class WarningConfig:
    message: str
    code: str | None = None


@dataclass
class AIConfig:
    enabled: bool = False
    provider: str | None = None
    custom_name: str | None = None


@dataclass
class DockerConfig:
    enabled: bool = False


@dataclass
class DatabaseConfig:
    type: str
    engine: str
    name: str
    host: str | None = None
    port: int | None = None
    username: str | None = None
    password_placeholder: str | None = None
    database_name: str | None = None
    docker_enabled: bool = False
    include_in_env: bool = True
    include_in_compose: bool = False
    sqlite_path: str | None = None
    create_data_dir: bool = False
    connection_variable: str | None = None
    usage: str | None = None
    firebase_type: str | None = None
    region: str | None = None
    table_name: str | None = None
    local_endpoint: str | None = None


@dataclass
class VersionSelection:
    version_mode: str
    version: str
    warnings: list[str] = field(default_factory=list)


@dataclass
class BackendConfig:
    enabled: bool = False
    language: str | None = None
    framework: str | None = None
    version_mode: str = "recommended"
    version: str | None = None
    orm: VersionSelection | None = None


@dataclass
class FrontendConfig:
    enabled: bool = False
    framework: str | None = None
    version_mode: str = "recommended"
    version: str | None = None
    react_version: str | None = None
    vite_version: str | None = None


@dataclass
class CssConfig:
    framework: str = "Ninguno"
    version_mode: str = "recommended"
    version: str | None = None
    extra_dependencies: list[str] = field(default_factory=list)


@dataclass
class RuntimeToolSelection:
    selected_version: str | None = None
    recommended: str | None = None
    minimum: str | None = None
    installed: bool = False
    use_installed: bool = False
    command: str | None = None
    warnings: list[str] = field(default_factory=list)


@dataclass
class RuntimeConfig:
    python: RuntimeToolSelection | None = None
    node: RuntimeToolSelection | None = None
    npm: RuntimeToolSelection | None = None
    pnpm: RuntimeToolSelection | None = None
    yarn: RuntimeToolSelection | None = None
    docker: RuntimeToolSelection | None = None
    docker_compose: RuntimeToolSelection | None = None
    dotnet: RuntimeToolSelection | None = None
    java: RuntimeToolSelection | None = None
    maven: RuntimeToolSelection | None = None
    gradle: RuntimeToolSelection | None = None
    php: RuntimeToolSelection | None = None
    composer: RuntimeToolSelection | None = None
    go: RuntimeToolSelection | None = None
    git: RuntimeToolSelection | None = None
    winget: RuntimeToolSelection | None = None


@dataclass
class FrameworkVersionConfig:
    selections: dict[str, VersionSelection] = field(default_factory=dict)


@dataclass
class ProjectConfig:
    project_name: str
    destination_root: str
    description: str
    project_path: str
    ai: AIConfig = field(default_factory=AIConfig)
    docker: DockerConfig = field(default_factory=DockerConfig)
    databases: list[DatabaseConfig] = field(default_factory=list)
    backend: BackendConfig = field(default_factory=BackendConfig)
    frontend: FrontendConfig = field(default_factory=FrontendConfig)
    css: CssConfig = field(default_factory=CssConfig)
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    framework_versions: FrameworkVersionConfig = field(default_factory=FrameworkVersionConfig)
    package_manager: str | None = None
    install_dependencies: bool = False
    overwrite_existing_generated: bool = False
    warnings: list[str] = field(default_factory=list)

    @property
    def project_dir(self) -> Path:
        return Path(self.project_path)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return _to_camel_case_dict(data)


def _to_camel_case_dict(value: Any) -> Any:
    if isinstance(value, dict):
        return {snake_to_camel(key): _to_camel_case_dict(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_to_camel_case_dict(item) for item in value]
    return value


def snake_to_camel(text: str) -> str:
    parts = text.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])
