from __future__ import annotations

import re
from pathlib import Path


PROJECT_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")
SEMVERISH_PATTERN = re.compile(r"^(?!latest$)(?!\*$)[~^<>]=?\s*[0-9]+(?:\.[0-9x]+){0,2}$|^[0-9]+(?:\.[0-9x]+){0,2}$")


def validate_project_name(name: str) -> tuple[bool, str | None]:
    if not name:
        return False, "El nombre del proyecto es obligatorio."
    if not PROJECT_NAME_PATTERN.match(name):
        return False, "Usa solo letras, números, guiones o guiones bajos."
    return True, None


def validate_destination(path_text: str) -> tuple[bool, str | None]:
    if not path_text:
        return False, "La carpeta destino es obligatoria."
    try:
        Path(path_text)
    except OSError as exc:
        return False, f"Ruta inválida: {exc}"
    return True, None


def validate_port(port_text: str) -> tuple[bool, str | None]:
    if not port_text.isdigit():
        return False, "El puerto debe ser numérico."
    port = int(port_text)
    if port < 1 or port > 65535:
        return False, "El puerto debe estar entre 1 y 65535."
    return True, None


def validate_semver_input(version: str) -> tuple[bool, str | None]:
    cleaned = version.strip()
    if cleaned.lower() == "latest" or cleaned == "*":
        return False, "No se permite usar `latest` ni `*`."
    if not SEMVERISH_PATTERN.match(cleaned):
        return False, "Escribe una versión específica válida como `0.115.0`, `^19.0.0` o `4.0.x`."
    return True, None


def validate_unique_database_name(existing_names: set[str], proposed: str) -> tuple[bool, str | None]:
    if proposed in existing_names:
        return False, "No se puede repetir el nombre lógico de la base de datos."
    return True, None
