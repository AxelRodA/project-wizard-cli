from __future__ import annotations

AI_PROVIDERS = [
    "Codex",
    "Cursor",
    "GitHub Copilot",
    "Claude Code",
    "Gemini CLI",
    "Otro",
]

BACKEND_LANGUAGES = {
    "JavaScript": ["Express", "Fastify", "AdonisJS", "Node puro"],
    "TypeScript": ["Express", "NestJS", "Fastify", "AdonisJS", "Node puro"],
    "Python": ["FastAPI", "Django REST Framework", "Flask"],
    ".NET": ["ASP.NET Core Web API"],
    "Java": ["Spring Boot"],
    "PHP": ["Laravel"],
    "Go": ["Gin", "Fiber", "Echo"],
}

FRONTEND_OPTIONS = [
    "React + Vite",
    "React + Next.js",
    "Vue + Vite",
    "Angular",
    "SvelteKit",
    "Vanilla JS",
]

LARAVEL_FRONTEND_OPTIONS = [
    "Laravel Blade",
    "Laravel + Inertia + React",
    "React + Vite",
    "Vue + Vite",
    "Angular",
]

DOTNET_FRONTEND_OPTIONS = [
    "React + Vite",
    "Angular",
    "Razor Pages básico",
]

CSS_FRAMEWORKS = [
    "Tailwind CSS",
    "Bootstrap",
    "Flowbite",
    "DaisyUI",
    "Material UI",
    "shadcn/ui",
    "Bulma",
    "Ninguno",
]

NODE_PACKAGE_MANAGERS = ["npm", "pnpm", "yarn"]

DATABASE_TYPES = ["SQL", "NoSQL"]
SQL_ENGINES = ["SQLite", "MySQL", "SQL Server", "PostgreSQL", "MariaDB", "Oracle"]
NOSQL_ENGINES = [
    "MongoDB",
    "Redis",
    "Amazon DynamoDB",
    "Apache Cassandra",
    "Firebase Realtime Database / Firestore",
    "Couchbase",
    "Neo4j",
    "InfluxDB",
]

REDIS_USAGES = ["cache", "queue", "sessions", "pub/sub"]
FIREBASE_TYPES = ["Firestore", "Realtime Database"]

VERSION_MODE_CHOICES = ["Estable recomendada", "Seleccionar versión específica"]

EXISTING_FOLDER_CHOICES = [
    "Cancelar",
    "Crear dentro de la carpeta existente",
    "Sobrescribir únicamente archivos generados",
    "Elegir otra carpeta",
]

RUNTIME_INSTALL_HINTS = {
    "node": [
        "Instalar Node.js LTS desde el sitio oficial.",
        "Usar nvm-windows para manejar varias versiones.",
        "Si `winget` está disponible: `winget install OpenJS.NodeJS.LTS`",
    ],
    "python": [
        "Instalar Python 3.13 con `winget install Python.Python.3.13`.",
        "O usar el instalador oficial y marcar `Add Python to PATH`.",
    ],
    "docker": [
        "Instalar Docker Desktop con `winget install Docker.DockerDesktop`.",
    ],
    "git": [
        "Instalar Git con `winget install Git.Git`.",
    ],
    "dotnet": [
        "Instalar .NET SDK 10 con `winget install Microsoft.DotNet.SDK.10`.",
    ],
    "java": [
        "Instalar Temurin 21 con `winget install EclipseAdoptium.Temurin.21.JDK`.",
    ],
    "go": [
        "Instalar Go con `winget install GoLang.Go`.",
    ],
    "php": [
        "Para PHP se recomienda instalación manual o usar Docker para un entorno controlado.",
    ],
    "composer": [
        "Composer requiere instalación manual en Windows y configuración de PATH.",
    ],
}
