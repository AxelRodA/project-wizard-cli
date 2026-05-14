from __future__ import annotations

RECOMMENDED_RUNTIMES = {
    "python": {
        "recommended": "3.13",
        "minimum": "3.11",
        "notes": "Usar versión estable soportada. Evitar versiones sin soporte.",
    },
    "node": {
        "recommended": "24",
        "minimum": "22",
        "notes": "Preferir LTS. Evitar ramas Current si no es necesario.",
    },
    "npm": {"recommended": "10", "minimum": "10"},
    "pnpm": {"recommended": "9", "minimum": "9"},
    "yarn": {"recommended": "1.22", "minimum": "1.22"},
    "docker": {"recommended": "stable", "minimum": "24"},
    "docker_compose": {"recommended": "stable", "minimum": "2.20"},
    "dotnet": {
        "recommended": "10",
        "minimum": "8",
        "notes": "Preferir versión LTS para producción.",
    },
    "java": {
        "recommended": "21",
        "minimum": "17",
        "notes": "Preferir JDK LTS.",
    },
    "maven": {"recommended": "3.9", "minimum": "3.8"},
    "gradle": {"recommended": "8.10", "minimum": "8.0"},
    "php": {"recommended": "8.3", "minimum": "8.2"},
    "composer": {"recommended": "2.7", "minimum": "2.6"},
    "go": {"recommended": "1.24", "minimum": "1.22"},
    "git": {"recommended": "2.40", "minimum": "2.30"},
    "winget": {"recommended": "stable", "minimum": "1.7"},
}

RECOMMENDED_FRAMEWORK_VERSIONS = {
    "backend": {
        "express": {"recommended": "^4.19.2", "runtime": {"node": ">=22"}},
        "nestjs": {"recommended": "^10.4.0", "runtime": {"node": ">=22"}},
        "fastify": {"recommended": "^4.28.1", "runtime": {"node": ">=22"}},
        "adonisjs": {"recommended": "^6.0.0", "runtime": {"node": ">=22"}},
        "node-puro": {"recommended": "22.x", "runtime": {"node": ">=22"}},
        "fastapi": {"recommended": "0.115.0", "runtime": {"python": ">=3.11"}},
        "flask": {"recommended": "3.0.3", "runtime": {"python": ">=3.11"}},
        "django-rest-framework": {
            "recommended": "3.15.2",
            "runtime": {"python": ">=3.11"},
        },
        "aspnet-core-webapi": {"recommended": "10.0", "runtime": {"dotnet": ">=8"}},
        "spring-boot": {"recommended": "4.0.x", "runtime": {"java": ">=17"}},
        "laravel": {"recommended": "^11.9.0", "runtime": {"php": ">=8.2"}},
        "gin": {"recommended": "v1.10.0", "runtime": {"go": ">=1.22"}},
        "fiber": {"recommended": "v2.52.5", "runtime": {"go": ">=1.22"}},
        "echo": {"recommended": "v4.12.0", "runtime": {"go": ">=1.22"}},
    },
    "frontend": {
        "react": {"recommended": "^19.0.0", "runtime": {"node": ">=22"}},
        "vite": {"recommended": "^6.0.7", "runtime": {"node": ">=22"}},
        "nextjs": {"recommended": "^15.1.0", "runtime": {"node": ">=22"}},
        "vue": {"recommended": "^3.5.13", "runtime": {"node": ">=22"}},
        "angular": {"recommended": "^19.0.0", "runtime": {"node": ">=22"}},
        "sveltekit": {"recommended": "^2.5.0", "runtime": {"node": ">=22"}},
    },
    "css": {
        "tailwindcss": {"recommended": "^3.4.13", "allowTailwind4": True},
        "bootstrap": {"recommended": "^5.3.3"},
        "flowbite": {"recommended": "^2.5.2", "requires": ["tailwindcss"]},
        "daisyui": {"recommended": "^4.12.14", "requires": ["tailwindcss"]},
        "material-ui": {"recommended": "^6.1.1", "requires": ["react"]},
        "shadcn-ui": {"recommended": "^0.9.3", "requires": ["tailwindcss", "react"]},
        "bulma": {"recommended": "^1.0.2"},
    },
    "drivers": {
        "postgresql": {"recommended": "2.9.9"},
        "mysql": {"recommended": "2.2.4"},
        "mongodb": {"recommended": "^6.9.0"},
        "redis": {"recommended": "^4.7.0"},
        "sqlalchemy": {"recommended": "2.0.36"},
        "alembic": {"recommended": "1.13.3"},
        "mongoose": {"recommended": "^8.7.0"},
    },
}

DOCKER_BASE_IMAGES = {
    "node": "node:24-alpine",
    "python": "python:3.13-slim",
    "go": "golang:1.24-alpine",
    "dotnet": "mcr.microsoft.com/dotnet/sdk:10.0",
    "php": "php:8.3-cli",
}
