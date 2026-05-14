from __future__ import annotations

import os
import sys
import traceback

from rich.console import Console

from wizard.cli import app

console = Console(stderr=True)


def _should_pause_on_exit() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty() and os.name == "nt"


def _pause() -> None:
    if _should_pause_on_exit():
        try:
            input("\nPresiona Enter para cerrar...")
        except EOFError:
            pass


if __name__ == "__main__":
    try:
        app()
        if len(sys.argv) == 1:
            _pause()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        console.print("\n[yellow]Operación cancelada por el usuario.[/yellow]")
        _pause()
        raise SystemExit(1)
    except Exception:
        console.print("[bold red]Ocurrió un error inesperado.[/bold red]")
        console.print(traceback.format_exc())
        _pause()
        raise SystemExit(1)
