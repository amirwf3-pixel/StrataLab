"""Reference records: normative standards and academic literature, kept apart.

The two authorities are deliberately modelled as different types with
different fields, because they answer different questions. A test standard
defines a procedure; a textbook explains it and can supply a worked
example. A normative claim may never rest on the textbook alone.

Bibliographic fields that have not been verified against a physical copy
are left absent and reported through :attr:`LiteratureReference.pending_fields`.
They are never filled with plausible-looking values.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, ClassVar

from stratalab.core.contract import ClauseReviewStatus


class EditionStatus(StrEnum):
    """Whether the currency of a cited standard edition has been confirmed."""

    VERIFIED_CURRENT = "verified_current"
    VERIFIED_SUPERSEDED = "verified_superseded"
    VERIFIED_WITHDRAWN = "verified_withdrawn"
    NOT_VERIFIED = "not_verified"


@dataclass(frozen=True)
class StandardReference:
    """A published test standard cited by a procedure."""

    id: str
    designation: str
    title: str
    publisher: str
    edition_status: EditionStatus
    edition_status_source: str
    clause_review: ClauseReviewStatus
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing the standard and how far it has been reviewed.
        """
        return {
            "kind": "standard",
            "id": self.id,
            "designation": self.designation,
            "title": self.title,
            "publisher": self.publisher,
            "edition_status": self.edition_status.value,
            "edition_status_source": self.edition_status_source,
            "clause_review": self.clause_review.value,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class LiteratureReference:
    """A textbook or paper cited for explanation or as a worked example."""

    id: str
    authors: tuple[str, ...]
    title: str
    edition: str
    chapter: str | None = None
    chapter_topic: str | None = None
    publication_year: int | None = None
    publisher: str | None = None
    isbn: str | None = None
    page: str | None = None
    provenance: str | None = None
    notes: str | None = None

    #: Fields that must be filled from a physical copy and are reported when absent.
    VERIFIABLE_FIELDS: ClassVar[tuple[str, ...]] = (
        "publication_year",
        "publisher",
        "isbn",
        "page",
    )

    @property
    def pending_fields(self) -> tuple[str, ...]:
        """Bibliographic fields that remain unverified.

        Returns:
            Names of the verifiable fields that have not been recorded.
        """
        return tuple(name for name in self.VERIFIABLE_FIELDS if getattr(self, name) is None)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable representation.

        Returns:
            Mapping describing the source, with unverified fields marked pending.
        """
        return {
            "kind": "literature",
            "id": self.id,
            "authors": list(self.authors),
            "title": self.title,
            "edition": self.edition,
            "chapter": self.chapter,
            "chapter_topic": self.chapter_topic,
            "publication_year": self.publication_year,
            "publisher": self.publisher,
            "isbn": self.isbn,
            "page": self.page,
            "pending_fields": list(self.pending_fields),
            "provenance": self.provenance,
            "notes": self.notes,
        }
