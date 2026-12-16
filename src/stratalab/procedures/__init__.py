"""Registered calculation procedures.

A procedure is only registered if its contract is complete. Import the
mapping through :func:`registered_procedures` so that validation runs.
"""

from __future__ import annotations

from stratalab.core.contract import ProcedureContract, validate_contract
from stratalab.core.procedure import CalculationFn
from stratalab.procedures import (
    particle_size_distribution,
    specific_gravity,
    water_content,
)

_REGISTRY: dict[str, tuple[ProcedureContract, CalculationFn]] = {
    water_content.PROCEDURE_ID: (water_content.CONTRACT, water_content.calculate),
    specific_gravity.PROCEDURE_ID: (specific_gravity.CONTRACT, specific_gravity.calculate),
    particle_size_distribution.PROCEDURE_ID: (
        particle_size_distribution.CONTRACT,
        particle_size_distribution.calculate,
    ),
}

for _contract, _calculate in _REGISTRY.values():
    validate_contract(_contract)


def registered_procedures() -> dict[str, tuple[ProcedureContract, CalculationFn]]:
    """Return the registered procedures, keyed by identifier.

    Returns:
        A copy of the internal registry mapping identifier to contract and
        calculation callable.
    """
    return dict(_REGISTRY)


__all__ = [
    "particle_size_distribution",
    "registered_procedures",
    "specific_gravity",
    "water_content",
]
