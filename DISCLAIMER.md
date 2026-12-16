# Disclaimer

**StrataLab is a calculation aid. It is not a substitute for engineering judgement, and it
carries no official status of any kind.**

## No conformance, certification or accreditation

StrataLab implements calculation methods that are described in, or associated with, published
geotechnical test standards. It does **not** claim conformance with any standard, and it is
**not** certified, accredited, validated or endorsed by ASTM International, ISO, AASHTO, BSI or
any other body. No such relationship exists or is implied.

Where a procedure cites a standard, the citation identifies the method the calculation follows.
It does not mean that the clauses of that standard have been read, that the procedural
requirements of the standard (specimen preparation, equipment, conditioning, replicate
determinations, acceptance criteria, reporting rules) have been implemented, or that results
produced by StrataLab would be accepted by an accredited laboratory.

Every output document states, in a generated conformance note, exactly what has and has not been
reviewed for the procedure that produced it. That note is generated from the procedure's
verification record; it is not editorial text.

## No professional engineering advice

Outputs are numerical results derived from data you supply. They are not engineering advice, not
a design, and not a substitute for review by a qualified and licensed engineer. Any use of a
result in design, construction, regulatory submission or contractual work is the sole
responsibility of the user and of the responsible engineer of record.

## Verification status is explicit, and is often incomplete

Each procedure records a verification state:

| Status | Meaning |
| --- | --- |
| `NOT_REVIEWED` | Implemented, not independently checked. |
| `TECHNICALLY_CHECKED` | Dimensionally correct, invariants and edge cases tested. |
| `BENCHMARK_VERIFIED` | Reproduces independently computed reference cases whose provenance is recorded in this repository. |
| `HUMAN_REVIEWED` | A named human has reviewed the implementation and its evidence. |

`HUMAN_REVIEWED` is only ever set together with the name of the reviewer, the date and the review
artifact. It is never inferred, and it is never claimed on the basis of automated checks or of
calculations performed by the implementation's author. Where no human review has taken place,
the repository says so, and the software says so in every output.

Do not describe an unreviewed calculation as human-verified. If you need verified results,
commission the review.

## No warranty

The software is provided under the Apache License 2.0, on an "AS IS" BASIS, WITHOUT WARRANTIES OR
CONDITIONS OF ANY KIND, either express or implied. See [`LICENSE`](LICENSE) for the full terms,
including the disclaimer of warranty and the limitation of liability.

## Data and privacy

StrataLab performs no network access, sends no telemetry and stores nothing outside the files you
give it. Inputs and outputs are plain JSON documents that you control.
