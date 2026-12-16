"""Reference registries: separate authorities, and no invented bibliography."""

from __future__ import annotations

import pytest

from stratalab.core.contract import ClauseReviewStatus
from stratalab.core.references.models import EditionStatus
from stratalab.core.references.registry import registry


class TestRegistryIntegrity:
    """The registries load and are internally consistent."""

    def test_both_registries_load(self) -> None:
        store = registry()
        assert store.standards
        assert store.literature

    def test_identifiers_are_unique(self) -> None:
        store = registry()
        assert len({s.id for s in store.standards}) == len(store.standards)
        assert len({s.id for s in store.literature}) == len(store.literature)

    def test_standards_and_literature_are_different_types(self) -> None:
        store = registry()
        assert type(store.standards[0]) is not type(store.literature[0])

    def test_unknown_standard_raises(self) -> None:
        with pytest.raises(LookupError, match="unknown standard"):
            registry().standard("astm-does-not-exist")

    def test_unknown_literature_raises(self) -> None:
        with pytest.raises(LookupError, match="unknown literature"):
            registry().source("no-such-book")


class TestStandardRecord:
    """The cited standard is recorded honestly."""

    def test_astm_d2216_is_registered(self) -> None:
        standard = registry().standard("astm-d2216-19")
        assert standard.designation == "ASTM D2216-19"
        assert standard.publisher == "ASTM International"

    def test_clauses_are_not_claimed_as_reviewed(self) -> None:
        standard = registry().standard("astm-d2216-19")
        assert standard.clause_review is ClauseReviewStatus.NOT_REVIEWED

    def test_edition_status_is_not_asserted_without_verification(self) -> None:
        standard = registry().standard("astm-d2216-19")
        assert standard.edition_status is EditionStatus.NOT_VERIFIED
        assert standard.edition_status_source


class TestLiteratureRecord:
    """Unverified bibliography is marked pending, never invented."""

    def test_das_seventh_edition_is_registered(self) -> None:
        source = registry().source("das-principles-7e-ch3")
        assert source.title == "Principles of Geotechnical Engineering"
        assert source.edition == "7th"
        assert source.authors == ("Das, Braja M.",)

    def test_chapter_mapping_is_recorded(self) -> None:
        source = registry().source("das-principles-7e-ch3")
        assert source.chapter == "3"
        assert source.chapter_topic is not None

    @pytest.mark.parametrize("field", ["publication_year", "publisher", "isbn", "page"])
    def test_unverified_fields_are_absent(self, field: str) -> None:
        source = registry().source("das-principles-7e-ch3")
        assert getattr(source, field) is None
        assert field in source.pending_fields

    def test_no_bibliographic_field_is_fabricated(self) -> None:
        source = registry().source("das-principles-7e-ch3")
        # If any of these were populated they would have to come from a physical
        # copy; none has been seen by the implementation.
        assert set(source.pending_fields) == {
            "publication_year",
            "publisher",
            "isbn",
            "page",
        }

    def test_provenance_is_recorded(self) -> None:
        source = registry().source("das-principles-7e-ch3")
        assert source.provenance is not None
        assert "owner" in source.provenance.lower()

    def test_pending_fields_appear_in_serialisation(self) -> None:
        payload = registry().source("das-principles-7e-ch3").to_dict()
        assert "pending_fields" in payload
        assert payload["publication_year"] is None
        assert payload["page"] is None


class TestSpecificGravitySourceMapping:
    """Specific gravity is chapter 2, section 2.4, and no page is invented."""

    def test_chapter_two_is_registered(self) -> None:
        source = registry().source("das-principles-7e-ch2")
        assert source.title == "Principles of Geotechnical Engineering"
        assert source.edition == "7th"
        assert source.authors == ("Das, Braja M.",)
        assert source.chapter == "2"

    def test_section_and_table_are_recorded(self) -> None:
        source = registry().source("das-principles-7e-ch2")
        assert source.chapter_topic is not None
        assert "origin of soil and grain size" in source.chapter_topic.lower()
        assert "section 2.4" in source.chapter_topic.lower()
        assert "table 2.4" in source.chapter_topic.lower()

    def test_page_is_pending_not_invented(self) -> None:
        """The page was never confirmed from the PDF, so it must stay absent."""
        source = registry().source("das-principles-7e-ch2")
        assert source.page is None
        assert "page" in source.pending_fields
        assert set(source.pending_fields) == {
            "publication_year",
            "publisher",
            "isbn",
            "page",
        }

    def test_provenance_names_the_owner_the_mapping_and_the_missing_page(self) -> None:
        """The registry records who verified what, and never a local file name."""

        source = registry().source("das-principles-7e-ch2")
        assert source.provenance is not None
        provenance = source.provenance.lower()
        assert "project owner" in provenance
        assert "local copy" in provenance
        assert "chapter 2" in provenance
        assert "section 2.4" in provenance
        assert "table 2.4" in provenance
        assert "page" in provenance
        assert "das- 7th eds.pdf" not in provenance
        assert ".pdf" not in provenance

    def test_quartz_reference_value_is_recorded(self) -> None:
        source = registry().source("das-principles-7e-ch2")
        assert source.notes is not None
        assert "2.65" in source.notes
        assert "quartz" in source.notes.lower()

    def test_the_typical_band_is_not_recorded_as_a_limit(self) -> None:
        source = registry().source("das-principles-7e-ch2")
        assert source.notes is not None
        lowered = source.notes.lower()
        assert "never as a physical limit" in lowered
        assert "never as a rejection criterion" in lowered

    def test_the_water_content_source_is_left_alone(self) -> None:
        """The chapter-3 entry belongs to water content and keeps its mapping."""
        assert registry().source("das-principles-7e-ch3").chapter == "3"


class TestRegistryValidation:
    """A malformed registry must fail loudly rather than load partially."""

    def test_missing_mandatory_field_raises(self) -> None:
        from stratalab.core.references.registry import _parse_standard

        with pytest.raises(ValueError, match="missing mandatory field"):
            _parse_standard({"id": "incomplete"})

    def test_invalid_enum_is_reported_with_context(self) -> None:
        from stratalab.core.references.registry import _parse_standard

        entry = {
            "id": "x",
            "designation": "X 1",
            "title": "T",
            "publisher": "P",
            "edition_status": "nonsense",
            "edition_status_source": "s",
            "clause_review": "not_reviewed",
        }
        with pytest.raises(ValueError, match="standard 'x'"):
            _parse_standard(entry)

    def test_authors_must_be_a_non_empty_list(self) -> None:
        from stratalab.core.references.registry import _parse_literature

        base = {"id": "x", "title": "T", "edition": "1st"}
        with pytest.raises(ValueError, match="non-empty array"):
            _parse_literature({**base, "authors": []})
        with pytest.raises(ValueError, match="non-empty array"):
            _parse_literature({**base, "authors": "Das"})

    def test_publication_year_must_be_an_integer_when_present(self) -> None:
        from stratalab.core.references.registry import _parse_literature

        entry = {
            "id": "x",
            "authors": ["A"],
            "title": "T",
            "edition": "1st",
            "publication_year": "2010",
        }
        with pytest.raises(ValueError, match="publication_year"):
            _parse_literature(entry)

    def test_duplicate_identifiers_are_rejected(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import stratalab.core.references.registry as module

        entry = {
            "id": "duplicated",
            "designation": "X 1",
            "title": "T",
            "publisher": "P",
            "edition_status": "not_verified",
            "edition_status_source": "s",
            "clause_review": "not_reviewed",
        }
        documents = {
            "standards.toml": {"standards": [entry, dict(entry)]},
            "literature.toml": {"literature": []},
        }
        monkeypatch.setattr(module, "_read_toml", lambda name: documents[name])
        module.registry.cache_clear()
        try:
            with pytest.raises(ValueError, match="duplicate standard"):
                module.registry()
        finally:
            module.registry.cache_clear()


class TestParticleSizeDistributionStandard:
    """The gradation standard is cited, and its clauses are not claimed as reviewed."""

    def test_astm_d6913_is_registered(self) -> None:
        standard = registry().standard("astm-d6913-17-2025")
        assert standard.designation == "ASTM D6913/D6913M-17(2025)"
        assert standard.publisher == "ASTM International"
        assert "sieve analysis" in standard.title.lower()

    def test_the_edition_status_records_its_source(self) -> None:
        standard = registry().standard("astm-d6913-17-2025")
        assert standard.edition_status is EditionStatus.VERIFIED_CURRENT
        assert "2025" in standard.edition_status_source
        assert "re-affirmation" in standard.edition_status_source

    def test_no_clause_is_claimed_as_reviewed(self) -> None:
        standard = registry().standard("astm-d6913-17-2025")
        assert standard.clause_review is ClauseReviewStatus.NOT_REVIEWED

    def test_the_notes_say_what_is_not_implemented(self) -> None:
        standard = registry().standard("astm-d6913-17-2025")
        assert standard.notes is not None
        assert "not implemented, performed or checked" in standard.notes
        assert "no other clause was read" in standard.notes


class TestGradationLiteratureRecord:
    """Chapter 2 covers gradation too, but no section number is invented for it."""

    def test_the_gradation_entry_is_separate_from_the_specific_gravity_one(self) -> None:
        gradation = registry().source("das-principles-7e-ch2-gradation")
        specific_gravity = registry().source("das-principles-7e-ch2")
        assert gradation.id != specific_gravity.id
        assert gradation.title == specific_gravity.title
        assert gradation.chapter == "2"

    def test_no_section_number_is_guessed(self) -> None:
        source = registry().source("das-principles-7e-ch2-gradation")
        assert source.chapter_topic is not None
        assert "gradation" in source.chapter_topic.lower()
        assert "section" not in source.chapter_topic.lower()
        assert "table" not in source.chapter_topic.lower()

    def test_the_bibliography_stays_pending(self) -> None:
        source = registry().source("das-principles-7e-ch2-gradation")
        assert set(source.pending_fields) == {
            "publication_year",
            "publisher",
            "isbn",
            "page",
        }
        assert source.page is None

    def test_the_provenance_records_what_was_not_confirmed(self) -> None:
        source = registry().source("das-principles-7e-ch2-gradation")
        assert source.provenance is not None
        assert "NOT recorded" in source.provenance
        assert "not opened" in source.provenance
