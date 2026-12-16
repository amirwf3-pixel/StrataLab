"""Diagnostics: structured, severity-classified findings about a calculation.

A calculation never fails silently. Every departure from the expected is
reported as a :class:`Diagnostic` with a stable machine-readable ``code``,
so that downstream tools, tests and reports can react to a specific
finding rather than to free text.

Severity semantics
------------------
``ERROR``
    Arithmetic inconsistency, impossible physical input, or a violated
    domain rule. **No result is produced.**
``WARNING``
    Unusual but physically possible. A result is produced and flagged.
``NOTE``
    Informational context (calculation basis, reference status).

Values are never silently clamped, corrected or substituted.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class Severity(StrEnum):
    """Severity of a diagnostic."""

    ERROR = "error"
    WARNING = "warning"
    NOTE = "note"


@dataclass(frozen=True)
class Diagnostic:
    """A single structured finding about an input document or calculation."""

    code: str
    """Stable identifier, for example ``"WC_NEGATIVE_WATER_MASS"``."""

    severity: Severity
    """How serious the finding is; see the module docstring."""

    message: str
    """Human-readable explanation."""

    field: str | None = None
    """Dotted path of the offending input field, when applicable."""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping with ``code``, ``severity``, ``message`` and ``field``.
        """
        return {
            "code": self.code,
            "severity": self.severity.value,
            "message": self.message,
            "field": self.field,
        }


def has_errors(diagnostics: tuple[Diagnostic, ...]) -> bool:
    """Report whether any diagnostic blocks a result.

    Args:
        diagnostics: Findings to inspect.

    Returns:
        ``True`` if at least one finding has severity ``ERROR``.
    """
    return any(diagnostic.severity is Severity.ERROR for diagnostic in diagnostics)
