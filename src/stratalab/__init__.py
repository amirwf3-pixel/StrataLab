"""StrataLab: deterministic, auditable geotechnical laboratory calculations.

The package is deliberately small in scope. It provides a pure calculation
core (:mod:`stratalab.core`), one or more registered procedures
(:mod:`stratalab.procedures`) and a command-line interface
(:mod:`stratalab.cli`). It performs no network access, no database access
and no machine learning.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = ["__version__"]
