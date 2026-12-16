"""Loading and lookup of the standards and literature registries.

The registries are plain TOML data files shipped with the package. They are
read-only at runtime and are validated on load, so a malformed registry
fails loudly rather than silently yielding an empty reference list.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any

from stratalab.core.contract import ClauseReviewStatus
from stratalab.core.references.models import (
    EditionStatus,
    LiteratureReference,
    StandardReference,
)

_STANDARDS_FILE = "standards.toml"
_LITERATURE_FILE = "literature.toml"


@dataclass(frozen=True)
class ReferenceRegistry:
    """The loaded contents of both registries."""

    standards: tuple[StandardReference, ...]
    literature: tuple[LiteratureReference, ...]

    def standard(self, reference_id: str) -> StandardReference:
        """Look up a standard by identifier.

        Args:
            reference_id: Registry identifier, for example ``"astm-d2216-19"``.

        Returns:
            The matching reference.

        Raises:
            LookupError: If the identifier is not registered.
        """
        for standard in self.standards:
            if standard.id == reference_id:
                return standard
        known = ", ".join(sorted(item.id for item in self.standards)) or "none"
        raise LookupError(f"unknown standard reference {reference_id!r} (known: {known})")

    def source(self, reference_id: str) -> LiteratureReference:
        """Look up a literature reference by identifier.

        Args:
            reference_id: Registry identifier.

        Returns:
            The matching reference.

        Raises:
            LookupError: If the identifier is not registered.
        """
        for item in self.literature:
            if item.id == reference_id:
                return item
        known = ", ".join(sorted(entry.id for entry in self.literature)) or "none"
        raise LookupError(f"unknown literature reference {reference_id!r} (known: {known})")


def _read_toml(filename: str) -> dict[str, Any]:
    """Read and parse a registry data file.

    Args:
        filename: Name of the file inside the registry data directory.

    Returns:
        The parsed document.

    Raises:
        FileNotFoundError: If the file is missing from the installation.
    """
    resource = (
        resources.files("stratalab")
        .joinpath("core")
        .joinpath("references")
        .joinpath("data")
        .joinpath(filename)
    )
    with resource.open("rb") as handle:
        return tomllib.load(handle)


def _require(raw: dict[str, Any], key: str, where: str) -> Any:
    """Return a mandatory key from a registry entry.

    Args:
        raw: The entry being parsed.
        key: Required key.
        where: Description of the entry, used in the error message.

    Returns:
        The value stored under ``key``.

    Raises:
        ValueError: If the key is absent.
    """
    if key not in raw:
        raise ValueError(f"{where}: missing mandatory field {key!r}")
    return raw[key]


def _parse_standard(raw: dict[str, Any]) -> StandardReference:
    """Build a :class:`StandardReference` from a TOML table.

    Args:
        raw: One ``[[standards]]`` table.

    Returns:
        The parsed reference.

    Raises:
        ValueError: If a mandatory field is missing or an enumeration is invalid.
    """
    identifier = str(_require(raw, "id", "standard"))
    where = f"standard {identifier!r}"
    try:
        edition_status = EditionStatus(str(_require(raw, "edition_status", where)))
        clause_review = ClauseReviewStatus(str(_require(raw, "clause_review", where)))
    except ValueError as exc:
        raise ValueError(f"{where}: {exc}") from exc

    return StandardReference(
        id=identifier,
        designation=str(_require(raw, "designation", where)),
        title=str(_require(raw, "title", where)),
        publisher=str(_require(raw, "publisher", where)),
        edition_status=edition_status,
        edition_status_source=str(_require(raw, "edition_status_source", where)),
        clause_review=clause_review,
        notes=None if raw.get("notes") is None else str(raw["notes"]),
    )


def _parse_literature(raw: dict[str, Any]) -> LiteratureReference:
    """Build a :class:`LiteratureReference` from a TOML table.

    Absent optional fields are stored as ``None`` so that they surface as
    "pending" rather than being invented.

    Args:
        raw: One ``[[literature]]`` table.

    Returns:
        The parsed reference.

    Raises:
        ValueError: If a mandatory field is missing.
    """
    identifier = str(_require(raw, "id", "literature"))
    where = f"literature {identifier!r}"
    authors = _require(raw, "authors", where)
    if not isinstance(authors, list) or not authors:
        raise ValueError(f"{where}: 'authors' must be a non-empty array")

    year = raw.get("publication_year")
    if year is not None and not isinstance(year, int):
        raise ValueError(f"{where}: 'publication_year' must be an integer when present")

    return LiteratureReference(
        id=identifier,
        authors=tuple(str(author) for author in authors),
        title=str(_require(raw, "title", where)),
        edition=str(_require(raw, "edition", where)),
        chapter=None if raw.get("chapter") is None else str(raw["chapter"]),
        chapter_topic=None if raw.get("chapter_topic") is None else str(raw["chapter_topic"]),
        publication_year=year,
        publisher=None if raw.get("publisher") is None else str(raw["publisher"]),
        isbn=None if raw.get("isbn") is None else str(raw["isbn"]),
        page=None if raw.get("page") is None else str(raw["page"]),
        provenance=None if raw.get("provenance") is None else str(raw["provenance"]),
        notes=None if raw.get("notes") is None else str(raw["notes"]),
    )


@lru_cache(maxsize=1)
def registry() -> ReferenceRegistry:
    """Load both registries, once per process.

    Returns:
        The validated :class:`ReferenceRegistry`.
    """
    standards_doc = _read_toml(_STANDARDS_FILE)
    literature_doc = _read_toml(_LITERATURE_FILE)

    standards = tuple(_parse_standard(entry) for entry in standards_doc.get("standards", []))
    literature = tuple(_parse_literature(entry) for entry in literature_doc.get("literature", []))

    for collection, kind in ((standards, "standard"), (literature, "literature")):
        identifiers = [item.id for item in collection]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError(f"duplicate {kind} reference identifiers in registry")

    return ReferenceRegistry(standards=standards, literature=literature)
