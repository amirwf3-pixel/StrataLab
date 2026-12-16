"""Pure calculation core: units, diagnostics, traces, contracts, references.

Nothing in this package performs input/output, reads the clock, uses
randomness or imports a web framework. That purity is what makes results
reproducible and reviewable; it is enforced by the test suite.
"""

from __future__ import annotations
