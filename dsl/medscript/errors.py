"""Error and diagnostic types for MedScript."""
from __future__ import annotations
from dataclasses import dataclass


class MedScriptSyntaxError(Exception):
    """Raised when lexing or parsing fails."""

    def __init__(self, message: str, line: int = 1, column: int = 1) -> None:
        self.line = line
        self.column = column
        super().__init__(f"Line {line}:{column}: {message}")


@dataclass(frozen=True)
class Diagnostic:
    code: str
    severity: str  # "error" | "warning"
    message: str
    line: int

