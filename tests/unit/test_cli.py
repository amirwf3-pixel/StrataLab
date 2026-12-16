"""Command-line interface behaviour and exit codes.

Every fixture path is absolute, so the suite behaves identically whatever the
current working directory is.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

import stratalab.procedures.water_content as water_content
from stratalab.cli import EXIT_OK, EXIT_REJECTED, EXIT_USAGE, main

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SRC = Path(__file__).resolve().parents[2] / "src"


def _fixture(name: str) -> str:
    """Return the absolute path of a JSON fixture.

    Args:
        name: File name inside ``tests/fixtures``.

    Returns:
        The absolute path as a string.
    """
    return str(FIXTURES / name)


class TestCalcCommand:
    """The calc command behaves predictably for every input class."""

    def test_writes_json_to_stdout(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "water-content", _fixture("wc_g_basic.json")])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        payload = json.loads(captured.out)
        assert payload["status"] == "ok"
        assert payload["result"]["reported_percent"] == 25.0

    def test_hyphenated_and_underscored_names_both_work(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water_content", _fixture("wc_g_basic.json")])
        assert code == EXIT_OK
        assert json.loads(capsys.readouterr().out)["status"] == "ok"

    def test_writes_output_file_when_asked(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "out.json"
        code = main(
            ["calc", "water-content", _fixture("wc_g_basic.json"), "--output", str(destination)]
        )
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert destination.exists()
        assert captured.out.strip() == str(destination)
        assert json.loads(destination.read_text(encoding="utf-8"))["status"] == "ok"

    def test_rejection_exits_one_and_produces_no_result(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", _fixture("wc_rejected_zero_solids.json")])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert "[ERROR]" in captured.err
        assert "no result was produced" in captured.err
        assert captured.out == ""

    def test_rejection_writes_no_output_file(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "should-not-exist.json"
        code = main(
            [
                "calc",
                "water-content",
                _fixture("wc_rejected_negative_water.json"),
                "-o",
                str(destination),
            ]
        )
        capsys.readouterr()
        assert code == EXIT_REJECTED
        assert not destination.exists()

    def test_rejected_output_document_would_never_be_written(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "rejected.json"
        main(
            [
                "calc",
                "water-content",
                _fixture("wc_rejected_zero_solids.json"),
                "-o",
                str(destination),
            ]
        )
        capsys.readouterr()
        assert not destination.exists()

    def test_warnings_are_reported_but_do_not_block(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        document = tmp_path / "high.json"
        document.write_text(
            json.dumps(
                {
                    "mass_unit": "g",
                    "container_mass": 10.0,
                    "container_plus_moist_mass": 110.0,
                    "container_plus_dry_mass": 30.0,
                }
            ),
            encoding="utf-8",
        )
        code = main(["calc", "water-content", str(document)])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "[WARNING]" in captured.err
        assert json.loads(captured.out)["result"]["reported_percent"] == 400.0

    def test_reporting_rounds_half_up_end_to_end(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "water-content", _fixture("wc_rounding_half_up.json")])
        payload = json.loads(capsys.readouterr().out)
        assert code == EXIT_OK
        assert payload["result"]["water_content_percent"] == pytest.approx(31.25, rel=1e-12)
        assert payload["result"]["reported_percent"] == 31.3

    def test_overflowing_input_is_reported_without_a_traceback(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        document = tmp_path / "overflow.json"
        document.write_text(
            json.dumps(
                {
                    "mass_unit": "g",
                    "container_mass": 0.0,
                    "container_plus_moist_mass": 1e300,
                    "container_plus_dry_mass": 1e-300,
                }
            ),
            encoding="utf-8",
        )
        code = main(["calc", "water-content", str(document)])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "WC_RESULT_NOT_FINITE" in captured.err
        assert "Traceback" not in captured.err

    def test_unknown_procedure_exits_two(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "atterberg", _fixture("wc_g_basic.json")])
        captured = capsys.readouterr()
        assert code == EXIT_USAGE
        assert "unknown procedure" in captured.err
        assert "water_content" in captured.err

    def test_missing_input_file_exits_two(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(tmp_path / "absent.json")])
        assert code == EXIT_USAGE
        assert "error:" in capsys.readouterr().err

    def test_malformed_json_exits_two(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        bad = tmp_path / "bad.json"
        bad.write_text("{oops", encoding="utf-8")
        code = main(["calc", "water-content", str(bad)])
        assert code == EXIT_USAGE
        assert "not valid JSON" in capsys.readouterr().err


class TestDispatch:
    """The CLI must run the callable registered for the requested procedure."""

    def test_dispatch_invokes_the_registered_callable(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        calls: list[dict[str, Any]] = []

        def registered(document: dict[str, Any]) -> Any:
            calls.append(document)
            return water_content.calculate(document)

        monkeypatch.setattr(
            "stratalab.cli.registered_procedures",
            lambda: {"water_content": (water_content.CONTRACT, registered)},
        )
        code = main(["calc", "water-content", _fixture("wc_g_basic.json")])
        capsys.readouterr()
        assert code == EXIT_OK
        assert len(calls) == 1, "the registered callable was not the one invoked"

    def test_dispatch_uses_the_registry_contract(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        renamed = replace(water_content.CONTRACT, title="Title supplied by the registry")
        monkeypatch.setattr(
            "stratalab.cli.registered_procedures",
            lambda: {"water_content": (renamed, water_content.calculate)},
        )
        code = main(["calc", "water-content", _fixture("wc_g_basic.json")])
        payload = json.loads(capsys.readouterr().out)
        assert code == EXIT_OK
        assert payload["procedure"]["title"] == "Title supplied by the registry"


class TestCrossProcessDeterminism:
    """Separate processes must produce byte-identical documents."""

    @staticmethod
    def _run(seed: str) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "PYTHONPATH": str(SRC), "PYTHONHASHSEED": seed}
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "stratalab.cli",
                "calc",
                "water-content",
                _fixture("wc_g_basic.json"),
            ],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(FIXTURES),  # deliberately not the repository root
            check=False,
        )

    def test_identical_output_across_hash_seeds(self) -> None:
        first = self._run("0")
        second = self._run("12345")
        third = self._run("999331")

        for completed in (first, second, third):
            assert completed.returncode == EXIT_OK, completed.stderr
        assert first.stdout, "no output document was produced"
        assert "water_content" in first.stdout

        assert first.stdout == second.stdout
        assert first.stdout == third.stdout
        assert first.stderr == second.stderr


class TestProceduresCommand:
    """The procedures command documents what is implemented."""

    def test_lists_the_procedure_with_its_verification_state(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["procedures"])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "water_content" in captured.out
        assert "BENCHMARK_VERIFIED" in captured.out
        assert "clauses:not_reviewed" in captured.out
        assert "Human review: not performed." in captured.out


def test_no_command_is_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main([])
    assert excinfo.value.code == EXIT_USAGE


class TestOversizedIntegerInput:
    """V1: an integer beyond the double range is rejected through diagnostics."""

    @staticmethod
    def _write(tmp_path: Path) -> Path:
        path = tmp_path / "oversized.json"
        path.write_text(
            json.dumps(
                {
                    "mass_unit": "g",
                    "container_mass": 0,
                    "container_plus_moist_mass": 10**400,
                    "container_plus_dry_mass": 30,
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_rejected_without_a_traceback(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(self._write(tmp_path))])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "[ERROR] WC_VALUE_NOT_REPRESENTABLE" in captured.err
        assert "no result was produced" in captured.err
        assert "Traceback" not in captured.err
        assert "OverflowError" not in captured.err

    def test_no_output_file_is_written(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "never.json"
        code = main(["calc", "water-content", str(self._write(tmp_path)), "-o", str(destination)])
        capsys.readouterr()
        assert code == EXIT_REJECTED
        assert not destination.exists()


class TestNonFiniteInput:
    """V2: non-finite numbers never break the CLI or the document."""

    _MASSES = (
        '"mass_unit": "g", "container_mass": 10.0, '
        '"container_plus_moist_mass": 45.0, "container_plus_dry_mass": 30.0'
    )

    @classmethod
    def _write(cls, directory: Path, field: str, literal: str) -> Path:
        path = directory / f"{field}_{literal.strip('-')}.json"
        if field == "notes":
            body = "{" + cls._MASSES + ', "notes": ' + literal + "}"
        else:
            body = (
                '{"mass_unit": "g", "container_mass": 10.0, '
                '"container_plus_moist_mass": ' + literal + ', "container_plus_dry_mass": 30.0}'
            )
        path.write_text(body, encoding="utf-8")
        return path

    @pytest.mark.parametrize("literal", ["NaN", "Infinity", "-Infinity"])
    def test_non_finite_metadata_keeps_the_result(
        self, literal: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(self._write(tmp_path, "notes", literal))])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        payload = json.loads(captured.out)
        assert payload["status"] == "ok"
        assert payload["result"]["reported_percent"] == 75.0
        assert payload["input"]["notes"] is None
        assert "INPUT_VALUE_NOT_REPRESENTABLE" in captured.err
        assert "Traceback" not in captured.err

    @pytest.mark.parametrize("literal", ["NaN", "Infinity", "-Infinity"])
    def test_non_finite_mass_is_rejected_and_diagnostics_survive(
        self, literal: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(self._write(tmp_path, "mass", literal))])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "[ERROR] WC_VALUE_NOT_FINITE" in captured.err
        assert "no result was produced" in captured.err
        assert "Traceback" not in captured.err

    def test_findings_survive_a_serialisation_failure(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Diagnostics are printed before the document is assembled (V2).

        Nothing in normal operation makes serialisation fail any more, but the
        ordering is what guarantees that a future failure cannot hide a finding.
        """

        def boom(payload: dict[str, Any]) -> str:
            raise ValueError("simulated serialisation failure")

        monkeypatch.setattr("stratalab.cli.dump_document", boom)
        with pytest.raises(ValueError, match="simulated"):
            main(["calc", "water-content", _fixture("wc_g_basic.json")])
        assert "WC_STANDARD_CLAUSES_NOT_REVIEWED" in capsys.readouterr().err

    def test_output_file_written_on_success(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "out.json"
        code = main(
            [
                "calc",
                "water-content",
                str(self._write(tmp_path, "notes", "NaN")),
                "-o",
                str(destination),
            ]
        )
        capsys.readouterr()
        assert code == EXIT_OK
        payload = json.loads(destination.read_text(encoding="utf-8"))
        assert payload["input"]["notes"] is None
        assert payload["result"]["reported_percent"] == 75.0

    def test_output_file_not_written_on_rejection(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "never.json"
        code = main(
            [
                "calc",
                "water-content",
                str(self._write(tmp_path, "mass", "Infinity")),
                "-o",
                str(destination),
            ]
        )
        capsys.readouterr()
        assert code == EXIT_REJECTED
        assert not destination.exists()


class TestHighWaterBoundaryAtTheCli:
    """V3: the threshold is applied to the value the user sees."""

    @staticmethod
    def _write(directory: Path, moist: float) -> Path:
        path = directory / f"high_{moist}.json"
        path.write_text(
            json.dumps(
                {
                    "mass_unit": "g",
                    "container_mass": 10.0,
                    "container_plus_moist_mass": moist,
                    "container_plus_dry_mass": 30.0,
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_nominal_one_hundred_percent_is_accepted_without_a_warning(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(self._write(tmp_path, 50.0))])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "[WARNING]" not in captured.err
        assert json.loads(captured.out)["result"]["reported_percent"] == 100.0

    def test_above_the_threshold_still_warns(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "water-content", str(self._write(tmp_path, 50.02))])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "[WARNING] WC_HIGH_WATER_CONTENT" in captured.err
        assert json.loads(captured.out)["result"]["reported_percent"] == 100.1


class _Result:
    """A result payload supplied verbatim, for a hypothetical future procedure."""

    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def to_dict(self) -> dict[str, Any]:
        """Return the payload unchanged.

        Returns:
            The mapping supplied at construction.
        """
        return self._payload


class _Outcome:
    """An outcome whose verdict the CLI must not trust blindly (F2)."""

    procedure_id = water_content.PROCEDURE_ID
    procedure_version = water_content.PROCEDURE_VERSION
    diagnostics: tuple[Any, ...] = ()

    def __init__(self, result: _Result | None) -> None:
        self.result = result
        self.trace = _Result(
            {"procedure_id": "synthetic", "procedure_version": "0.0.0", "steps": []}
        )

    @property
    def ok(self) -> bool:
        """Whether a result was supplied.

        Returns:
            ``True`` when a result is present.
        """
        return self.result is not None


class TestNonFiniteOutputFromAProcedure:
    """A procedure cannot bypass the serialisation policy (F2).

    The registry is replaced with a stand-in that claims success while returning
    a value that cannot be written. The CLI must reject the document, because the
    document — not the procedure — decides whether a result may be presented.
    """

    @staticmethod
    def _install(monkeypatch: pytest.MonkeyPatch, payload: dict[str, Any]) -> None:
        def calculate(document: dict[str, Any]) -> _Outcome:
            return _Outcome(_Result(payload))

        monkeypatch.setattr(
            "stratalab.cli.registered_procedures",
            lambda: {"water_content": (water_content.CONTRACT, calculate)},
        )

    def test_rejects_a_nan_result(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._install(monkeypatch, {"reported_percent": float("nan")})
        code = main(["calc", "water-content", _fixture("wc_g_basic.json")])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "[ERROR] RESULT_VALUE_NOT_REPRESENTABLE (result.reported_percent)" in captured.err
        assert "no result was produced" in captured.err
        assert "Traceback" not in captured.err

    def test_writes_no_output_file(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._install(monkeypatch, {"nested": {"x": [float("-inf")]}})
        destination = tmp_path / "never.json"
        code = main(["calc", "water-content", _fixture("wc_g_basic.json"), "-o", str(destination)])
        capsys.readouterr()
        assert code == EXIT_REJECTED
        assert not destination.exists()

    def test_finite_synthetic_result_still_succeeds(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Control: the policy rejects non-finite output, not synthetic output."""
        self._install(monkeypatch, {"value": 42.0})
        destination = tmp_path / "ok.json"
        code = main(["calc", "water-content", _fixture("wc_g_basic.json"), "-o", str(destination)])
        capsys.readouterr()
        assert code == EXIT_OK
        assert json.loads(destination.read_text(encoding="utf-8"))["status"] == "ok"


class TestSpecificGravityThroughTheCli:
    """The second procedure is reachable, and behaves like the first."""

    def test_writes_json_to_stdout(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "specific-gravity", _fixture("sg_oven_dry_g.json")])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        payload = json.loads(captured.out)
        assert payload["status"] == "ok"
        assert payload["result"]["reported_specific_gravity"] == 2.67
        assert payload["result"]["method"] == "oven_dry"

    def test_hyphenated_and_underscored_names_both_work(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "specific_gravity", _fixture("sg_oven_dry_g.json")])
        assert code == EXIT_OK
        assert json.loads(capsys.readouterr().out)["status"] == "ok"

    def test_writes_output_file_when_asked(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        destination = tmp_path / "sg.json"
        code = main(
            ["calc", "specific-gravity", _fixture("sg_oven_dry_g.json"), "-o", str(destination)]
        )
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert captured.out.strip() == str(destination)
        assert json.loads(destination.read_text(encoding="utf-8"))["status"] == "ok"

    def test_moist_route_is_reachable(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "specific-gravity", _fixture("sg_moist_g.json")])
        payload = json.loads(capsys.readouterr().out)
        assert code == EXIT_OK
        assert payload["result"]["method"] == "moist"
        assert payload["result"]["water_content_percent"] == 25.0

    def test_rejected_document_writes_no_result(self, capsys: pytest.CaptureFixture[str]) -> None:
        code = main(["calc", "specific-gravity", _fixture("sg_rejected_impossible.json")])
        captured = capsys.readouterr()
        assert code == EXIT_REJECTED
        assert captured.out == ""
        assert "SG_DISPLACED_WATER_NOT_POSITIVE" in captured.err
        assert "no result was produced" in captured.err

    def test_a_warning_is_reported_but_does_not_block(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "specific-gravity", _fixture("sg_outside_range.json")])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "[WARNING] SG_OUTSIDE_TYPICAL_RANGE" in captured.err
        assert json.loads(captured.out)["result"]["reported_specific_gravity"] == 3.75

    def test_document_is_strict_json(self, capsys: pytest.CaptureFixture[str]) -> None:
        main(["calc", "specific-gravity", _fixture("sg_oven_dry_g.json")])
        rendered = capsys.readouterr().out
        assert "NaN" not in rendered
        assert "Infinity" not in rendered
        assert json.loads(rendered)["schema_version"]

    def test_procedures_command_lists_both_procedures(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["procedures"])
        captured = capsys.readouterr()
        assert code == EXIT_OK
        assert "specific_gravity" in captured.out
        assert "water_content" in captured.out

    def test_unknown_procedure_names_the_known_ones(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["calc", "atterberg", _fixture("sg_oven_dry_g.json")])
        captured = capsys.readouterr()
        assert code == EXIT_USAGE
        assert "specific_gravity" in captured.err
        assert "water_content" in captured.err


class TestSpecificGravityCrossProcessDeterminism:
    """The new procedure is deterministic across processes, not just within one."""

    def _run(self, seed: str) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "PYTHONPATH": str(SRC), "PYTHONHASHSEED": seed}
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "stratalab.cli",
                "calc",
                "specific-gravity",
                _fixture("sg_oven_dry_g.json"),
            ],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(FIXTURES),  # deliberately not the repository root
            check=False,
        )

    def test_identical_output_across_hash_seeds(self) -> None:
        first = self._run("0")
        second = self._run("12345")
        third = self._run("999331")
        for completed in (first, second, third):
            assert completed.returncode == EXIT_OK, completed.stderr
        assert first.stdout, "no output document was produced"
        assert "specific_gravity" in first.stdout
        assert first.stdout == second.stdout
        assert first.stdout == third.stdout
        assert first.stderr == second.stderr
