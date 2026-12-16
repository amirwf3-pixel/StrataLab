# Contributing to StrataLab

StrataLab exists to make geotechnical calculations checkable. A contribution that adds a
calculation is a contribution to a verification effort with some code attached. Please read this
before opening a pull request.

## Ground rules

1. **No claim language.** StrataLab is not certified, not accredited, and does not claim
   conformance with any standard. Do not add text suggesting otherwise. The words in
   `stratalab.core.conformance.BANNED_STEMS` are rejected by the test suite.
2. **No AI-generated engineering values.** Calculations must be deterministic implementations of a
   documented relation. An AI may help write code; it may not produce the numbers a user sees.
3. **No duplicate physics.** If a quantity already exists, reuse it. Atterberg limits must obtain
   their water contents from the water-content procedure rather than reimplementing it.
4. **Do not invent references.** Never add a page number, ISBN, clause number, publication year or
   worked-example number you have not read in a copy you have access to. Leave the field absent; the
   registry reports it as pending.
5. **Do not claim human review you do not have.** `HUMAN_REVIEWED` requires a named reviewer, a
   date and a review artifact.

## Adding a procedure

Create `src/stratalab/procedures/<name>.py` exporting three names: `PROCEDURE_ID`,
`PROCEDURE_VERSION` and `CONTRACT`, plus a `calculate(document) -> CalculationOutcome` function.
Then register it in `src/stratalab/procedures/__init__.py`.

The checklist, in order:

- [ ] **Basis.** Decide whether the procedure is `NORMATIVE` (a published test standard),
      `ACADEMIC` (a relation from the literature) or `DERIVED_RELATIONSHIP` (a mathematical
      identity such as a weight-volume relation). Only the first needs a standard.
- [ ] **Contract.** Fill every field: method, input units, output units, assumptions, limitations,
      deviations from the cited method. The registry refuses incomplete contracts.
- [ ] **Citations.** Add new records to `core/references/data/standards.toml` or
      `literature.toml`. Record the edition status honestly — `not_verified` is a valid and
      respectable value.
- [ ] **Units.** Take every physical input through `stratalab.core.units`. Compatible units convert;
      incompatible dimensions raise. Normalise to a canonical unit before arithmetic.
- [ ] **Validation.** User-data problems become `ERROR` diagnostics, never exceptions and never
      silent defaults. Impossible inputs must produce *no result*.
- [ ] **Trace.** Emit a `CalculationTrace` with one step per intermediate quantity, each with its
      expression, value and unit. A reviewer must be able to recompute the answer by hand from the
      trace alone.
- [ ] **Verification.** Add reference cases to `tests/fixtures/` with the arithmetic that produced
      the expected value. Record provenance, including who computed it and whether a human has
      confirmed it. Never describe an author's own arithmetic as human verification.
- [ ] **Tests.** Normal cases, unit conversions, boundary and invalid inputs, and determinism
      (the same input must give byte-identical output).
- [ ] **Record.** Write `docs/verification/<name>.md` stating what is verified and what is not.

## Local checks

These are the same checks CI runs, in the same order:

```bash
ruff check .
ruff format --check .
mypy src
pytest --cov --cov-report=term-missing
```

The test suite must pass without warnings. Coverage of the core must stay at or above the
threshold configured in `pyproject.toml`.

## Diagnostic codes

Give every finding a stable code, prefixed by the procedure, for example `WC_ZERO_OR_NEGATIVE_DRY_MASS`.
Codes are part of the public interface: a report, a test or a downstream tool may depend on one, so
do not rename a code without a changelog entry.

## Changing a calculation

A change that alters the numeric output of a published procedure is a breaking change, even if it
corrects a bug. Document it in `CHANGELOG.md`, explain the impact, and bump the procedure version.
Engineers may have relied on the previous value.

## Licensing of contributions

By contributing you agree that your contribution is licensed under the Apache License 2.0.
