from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined


class TemplateRenderer:
    def __init__(self) -> None:
        templates_root = Path(__file__).parent / "templates"
        self.environment = Environment(
            loader=FileSystemLoader(str(templates_root)),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
            undefined=StrictUndefined,
        )

    def render(self, template_name: str, context: dict) -> str:
        template = self.environment.get_template(template_name)
        return template.render(**context)
