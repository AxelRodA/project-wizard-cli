from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass

from wizard.models import RuntimeToolSelection
from wizard.version_matrix import RECOMMENDED_RUNTIMES


COMMAND_MATRIX = {
    "python": ["python", "--version"],
    "py": ["py", "--version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "pnpm": ["pnpm", "--version"],
    "yarn": ["yarn", "--version"],
    "docker": ["docker", "--version"],
    "docker_compose": ["docker", "compose", "version"],
    "dotnet": ["dotnet", "--version"],
    "java": ["java", "--version"],
    "maven": ["mvn", "--version"],
    "gradle": ["gradle", "--version"],
    "php": ["php", "--version"],
    "composer": ["composer", "--version"],
    "go": ["go", "version"],
    "git": ["git", "--version"],
    "winget": ["winget", "--version"],
}


@dataclass
class RuntimeDetection:
    tool: str
    installed: bool
    version: str | None
    raw_output: str
    command: str


def detect_runtime(tool: str) -> RuntimeDetection:
    command = COMMAND_MATRIX[tool]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            shell=False,
        )
    except FileNotFoundError:
        return RuntimeDetection(tool=tool, installed=False, version=None, raw_output="", command=" ".join(command))

    output = (completed.stdout or completed.stderr).strip()
    version = extract_version(output)
    return RuntimeDetection(
        tool=tool,
        installed=completed.returncode == 0 and version is not None,
        version=version,
        raw_output=output,
        command=" ".join(command),
    )


def extract_version(raw_output: str) -> str | None:
    match = re.search(r"(\d+(?:\.\d+){0,3})", raw_output)
    return match.group(1) if match else None


def compare_versions(installed: str, minimum: str) -> int:
    installed_tuple = normalize_version(installed)
    minimum_tuple = normalize_version(minimum)
    if installed_tuple < minimum_tuple:
        return -1
    if installed_tuple > minimum_tuple:
        return 1
    return 0


def normalize_version(version: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", version)
    return tuple(int(part) for part in parts[:3])


def build_runtime_selection(tool: str) -> RuntimeToolSelection:
    detection = detect_runtime(tool)
    runtime_info = RECOMMENDED_RUNTIMES.get(tool, {})
    selection = RuntimeToolSelection(
        selected_version=detection.version,
        recommended=runtime_info.get("recommended"),
        minimum=runtime_info.get("minimum"),
        installed=detection.installed,
        use_installed=detection.installed,
        command=detection.command,
    )

    if not detection.installed:
        selection.warnings.append(f"{tool} no está instalado o no se pudo detectar.")
        return selection

    minimum = runtime_info.get("minimum")
    recommended = runtime_info.get("recommended")
    if minimum and compare_versions(detection.version or "0", minimum) < 0:
        selection.warnings.append(
            f"{tool} detectado: {detection.version}. Mínimo recomendado: {minimum}."
        )
    elif recommended and recommended.isdigit() and compare_versions(detection.version or "0", recommended) > 0:
        selection.warnings.append(
            f"{tool} detectado: {detection.version}. La versión recomendada es {recommended}."
        )
    return selection
