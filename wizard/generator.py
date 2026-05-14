from __future__ import annotations

import json
from pathlib import Path

from wizard.models import DatabaseConfig, ProjectConfig
from wizard.template_renderer import TemplateRenderer
from wizard.version_matrix import DOCKER_BASE_IMAGES


class ProjectGenerator:
    def __init__(self) -> None:
        self.renderer = TemplateRenderer()

    def generate(self, config: ProjectConfig) -> None:
        project_dir = config.project_dir
        project_dir.mkdir(parents=True, exist_ok=True)
        self._write_common_files(config)
        self._write_ai_files(config)
        self._write_backend(config)
        self._write_frontend(config)
        self._write_docker(config)

    def _write_common_files(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        self._write(project_path=config.project_dir / "README.md", template="common/README.md.j2", context=context)
        self._write(project_path=config.project_dir / ".env.example", template="common/env.example.j2", context=context)
        self._write(project_path=config.project_dir / ".gitignore", template="common/gitignore.j2", context=context)
        self._write(project_path=config.project_dir / "project.config.json", content=json.dumps(config.to_dict(), indent=2, ensure_ascii=False))
        if config.runtime.node:
            self._write(project_path=config.project_dir / ".nvmrc", content=(config.runtime.node.recommended or "24") + "\n")
        if config.runtime.python:
            self._write(project_path=config.project_dir / ".python-version", content=(config.runtime.python.recommended or "3.13") + "\n")

    def _write_ai_files(self, config: ProjectConfig) -> None:
        if not config.ai.enabled or not config.ai.provider:
            return
        context = self._build_context(config)
        provider = config.ai.provider
        if provider == "Codex":
            self._write(config.project_dir / "AGENTS.md", "ai/AGENTS.md.j2", context)
            self._write(config.project_dir / ".codex" / "AGENTS.md", "ai/AGENTS.md.j2", context)
            self._write(config.project_dir / ".codex" / "config.toml", "ai/codex-config.toml.j2", context)
        elif provider == "Cursor":
            self._write(config.project_dir / ".cursor" / "rules" / "project-rules.mdc", "ai/cursor-rules.mdc.j2", context)
        elif provider == "GitHub Copilot":
            self._write(config.project_dir / ".github" / "copilot-instructions.md", "ai/copilot-instructions.md.j2", context)
        elif provider == "Claude Code":
            self._write(config.project_dir / "CLAUDE.md", "ai/CLAUDE.md.j2", context)
        elif provider == "Gemini CLI":
            self._write(config.project_dir / "GEMINI.md", "ai/GEMINI.md.j2", context)
        else:
            self._write(config.project_dir / "AI_RULES.md", "ai/AI_RULES.md.j2", context)

    def _write_backend(self, config: ProjectConfig) -> None:
        framework = (config.backend.framework or "").lower()
        if framework == "fastapi":
            self._write_fastapi(config)
        elif framework == "flask":
            self._write_flask(config)
        elif framework == "express" and config.backend.language == "TypeScript":
            self._write_express_ts(config)
        elif framework == "laravel":
            self._write_laravel(config)

    def _write_frontend(self, config: ProjectConfig) -> None:
        if not config.frontend.enabled or not config.frontend.framework:
            return
        if config.frontend.framework == "React + Vite":
            self._write_react_vite(config)
        elif config.frontend.framework == "Laravel Blade":
            self._write(
                config.project_dir / "backend" / "resources" / "views" / "welcome.blade.php",
                "frontend/laravel-blade/welcome.blade.php.j2",
                self._build_context(config),
            )

    def _write_docker(self, config: ProjectConfig) -> None:
        if not config.docker.enabled:
            return
        context = self._build_context(config)
        self._write(config.project_dir / "docker-compose.yml", "common/docker-compose.yml.j2", context)
        self._write(config.project_dir / ".dockerignore", content=".git\n__pycache__\nnode_modules\n.venv\n")

    def _write_fastapi(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        files = {
            "backend/app/main.py": "backend/fastapi/app_main.py.j2",
            "backend/app/core/config.py": "backend/fastapi/core_config.py.j2",
            "backend/app/api/routes/health.py": "backend/fastapi/health.py.j2",
            "backend/app/db/session.py": "backend/fastapi/session.py.j2",
            "backend/requirements.txt": "backend/fastapi/requirements.txt.j2",
            "backend/Dockerfile": "backend/fastapi/Dockerfile.j2",
            "backend/.python-version": "backend/fastapi/python-version.j2",
        }
        for relative_path, template in files.items():
            self._write(config.project_dir / relative_path, template, context)
        for extra_dir in ["backend/app/models", "backend/app/schemas", "backend/app/services"]:
            (config.project_dir / extra_dir).mkdir(parents=True, exist_ok=True)

    def _write_flask(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        files = {
            "backend/app/__init__.py": "backend/flask/app_init.py.j2",
            "backend/app/routes/health.py": "backend/flask/health.py.j2",
            "backend/app/config.py": "backend/flask/config.py.j2",
            "backend/app/db.py": "backend/flask/db.py.j2",
            "backend/run.py": "backend/flask/run.py.j2",
            "backend/requirements.txt": "backend/flask/requirements.txt.j2",
            "backend/.python-version": "backend/flask/python-version.j2",
        }
        for relative_path, template in files.items():
            self._write(config.project_dir / relative_path, template, context)
        for extra_dir in ["backend/app/models", "backend/app/services"]:
            (config.project_dir / extra_dir).mkdir(parents=True, exist_ok=True)

    def _write_express_ts(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        files = {
            "backend/src/app.ts": "backend/express-ts/app.ts.j2",
            "backend/src/server.ts": "backend/express-ts/server.ts.j2",
            "backend/src/routes/health.routes.ts": "backend/express-ts/health.routes.ts.j2",
            "backend/src/config/env.ts": "backend/express-ts/env.ts.j2",
            "backend/package.json": "backend/express-ts/package.json.j2",
            "backend/tsconfig.json": "backend/express-ts/tsconfig.json.j2",
            "backend/Dockerfile": "backend/express-ts/Dockerfile.j2",
            "backend/.nvmrc": "backend/express-ts/nvmrc.j2",
        }
        for relative_path, template in files.items():
            self._write(config.project_dir / relative_path, template, context)
        for extra_dir in ["backend/src/db", "backend/src/modules"]:
            (config.project_dir / extra_dir).mkdir(parents=True, exist_ok=True)

    def _write_laravel(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        files = {
            "backend/README.md": "backend/laravel/README.md.j2",
            "backend/composer.json": "backend/laravel/composer.json.j2",
            "backend/.env.example": "backend/laravel/env.example.j2",
            "backend/routes/web.php": "backend/laravel/web.php.j2",
            "backend/routes/api.php": "backend/laravel/api.php.j2",
            "backend/app/Http/Controllers/HealthController.php": "backend/laravel/HealthController.php.j2",
            "backend/Dockerfile": "backend/laravel/Dockerfile.j2",
        }
        for relative_path, template in files.items():
            self._write(config.project_dir / relative_path, template, context)

    def _write_react_vite(self, config: ProjectConfig) -> None:
        context = self._build_context(config)
        files = {
            "frontend/src/App.tsx": "frontend/react-vite/App.tsx.j2",
            "frontend/src/main.tsx": "frontend/react-vite/main.tsx.j2",
            "frontend/src/api/client.ts": "frontend/react-vite/client.ts.j2",
            "frontend/src/pages/Home.tsx": "frontend/react-vite/Home.tsx.j2",
            "frontend/src/components/StackCard.tsx": "frontend/react-vite/StackCard.tsx.j2",
            "frontend/src/styles.css": "frontend/react-vite/styles.css.j2",
            "frontend/package.json": "frontend/react-vite/package.json.j2",
            "frontend/vite.config.ts": "frontend/react-vite/vite.config.ts.j2",
            "frontend/tsconfig.json": "frontend/react-vite/tsconfig.json.j2",
            "frontend/Dockerfile": "frontend/react-vite/Dockerfile.j2",
            "frontend/.nvmrc": "frontend/react-vite/nvmrc.j2",
        }
        for relative_path, template in files.items():
            self._write(config.project_dir / relative_path, template, context)

    def _build_context(self, config: ProjectConfig) -> dict:
        return {
            "config": config,
            "databases": config.databases,
            "backend_image": self._docker_image_for_backend(config),
            "frontend_image": DOCKER_BASE_IMAGES["node"],
            "has_database": any(db.engine for db in config.databases),
            "env_lines": self._env_lines(config.databases),
            "compose_services": self._compose_services(config),
        }

    def _docker_image_for_backend(self, config: ProjectConfig) -> str:
        language = config.backend.language
        if language == "Python":
            return DOCKER_BASE_IMAGES["python"]
        if language in {"JavaScript", "TypeScript"}:
            return DOCKER_BASE_IMAGES["node"]
        if language == "PHP":
            return DOCKER_BASE_IMAGES["php"]
        if language == "Go":
            return DOCKER_BASE_IMAGES["go"]
        if language == ".NET":
            return DOCKER_BASE_IMAGES["dotnet"]
        return DOCKER_BASE_IMAGES["python"]

    def _env_lines(self, databases: list[DatabaseConfig]) -> list[str]:
        lines: list[str] = []
        for db in databases:
            if not db.include_in_env:
                continue
            if db.engine == "SQLite":
                lines.append(f"SQLITE_PATH={db.sqlite_path}")
            elif db.engine == "PostgreSQL":
                lines.append(
                    f"DATABASE_URL=postgresql://{db.username}:{db.password_placeholder}@{db.host}:{db.port}/{db.database_name}"
                )
            elif db.engine in {"MySQL", "MariaDB"}:
                lines.append(
                    f"DATABASE_URL=mysql://{db.username}:{db.password_placeholder}@{db.host}:{db.port}/{db.database_name}"
                )
            elif db.engine == "MongoDB":
                lines.append(
                    f"MONGO_URL=mongodb://{db.username}:{db.password_placeholder}@{db.host}:{db.port}/{db.database_name}"
                )
            elif db.engine == "Redis":
                auth = f":{db.password_placeholder}@" if db.password_placeholder else ""
                lines.append(f"REDIS_URL=redis://{auth}{db.host}:{db.port}")
        return lines

    def _compose_services(self, config: ProjectConfig) -> list[dict]:
        services = []
        if config.backend.enabled:
            services.append(
                {
                    "name": "backend",
                    "kind": "app",
                    "port": "8000:8000" if config.backend.language in {"Python", "PHP"} else "3000:3000",
                    "dockerfile": "./backend/Dockerfile",
                    "context": "./backend",
                }
            )
        if config.frontend.enabled:
            services.append(
                {
                    "name": "frontend",
                    "kind": "app",
                    "port": "5173:5173",
                    "dockerfile": "./frontend/Dockerfile",
                    "context": "./frontend",
                }
            )
        for db in config.databases:
            if not db.include_in_compose:
                continue
            if db.engine == "PostgreSQL":
                services.append({"name": "postgres", "kind": "database", "port": "5432:5432", "image": "postgres:16-alpine", "volume_path": "/var/lib/postgresql/data"})
            elif db.engine == "MySQL":
                services.append({"name": "mysql", "kind": "database", "port": "3306:3306", "image": "mysql:8.4", "volume_path": "/var/lib/mysql"})
            elif db.engine == "MongoDB":
                services.append({"name": "mongodb", "kind": "database", "port": "27017:27017", "image": "mongo:8.0", "volume_path": "/data/db"})
            elif db.engine == "Redis":
                services.append({"name": "redis", "kind": "database", "port": "6379:6379", "image": "redis:7.4-alpine", "volume_path": "/data"})
        return services

    def _write(self, project_path: Path, template: str | None = None, context: dict | None = None, content: str | None = None) -> None:
        project_path.parent.mkdir(parents=True, exist_ok=True)
        overwrite_allowed = False
        if context and context.get("config") is not None:
            overwrite_allowed = context["config"].overwrite_existing_generated
        if project_path.exists() and not overwrite_allowed:
            return
        final_content = content if content is not None else self.renderer.render(template or "", context or {})
        project_path.write_text(final_content, encoding="utf-8")
