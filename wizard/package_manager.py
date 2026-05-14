from __future__ import annotations

from wizard.runtime_checker import build_runtime_selection


def detect_package_manager(manager: str) -> tuple[bool, str | None]:
    selection = build_runtime_selection(manager)
    return selection.installed, selection.selected_version
