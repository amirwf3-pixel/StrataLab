# Legal and about content — approval record (PENDING TEMPLATE)

> ## PENDING — NOTHING APPROVED, NOTHING SUPPLIED, NOTHING REVIEWED
>
> This file is a **template**, created so that Phase 0 acceptance criteria 2 and 3 have an evidence
> artefact that can be inspected, instead of an adjective. It records **no** supplier, **no** adviser,
> **no** approval, **no** date and **no** approved hash. Every row below is in its initial state.
>
> Filling a row in is an act by the people named in §2 — not by an agent, not by a pull request, and not
> by the reviewer of this document. Until such an act happens and the row is filled in with real
> evidence, criteria 2 and 3 of Phase 0 are **not met** and Phase 1 does not open.

**Prepared:** 2026-12-16, against `main` at `770e4ba7b834b75bfa647a9a503cd6f7472452d3`.
**Class of document:** approval metadata and references only. It is not legal text, not legal advice and
not an authorisation to publish anything.
**Owner of this record:** unresolved — the Product Owner named at the Phase 0 sign-off (roadmap §11
Phase 0; decision record §8).
**Reviewer of this template:** unresolved. Required review method: **M6** — review by a named person.
**Authority:** none. No decision in the roadmap, the decision record, the claims register or any ADR is
changed by this file.

---

## 1. What this record exists to do

Roadmap §11 Phase 0 criteria 2 and 3 require that:

- the **disclaimer text** is approved for publication (criterion 2); and
- the **legal and about content set** is supplied and approved — D-1 answered, operator identification
  and contact route recorded, terms, privacy and disclaimer text reviewed by a qualified adviser — so
  that Phase 1 can render it without drafting legal text (criterion 3).

Neither criterion can be met by writing about approval. Both are met only when this record contains the
evidence: who supplied the content, who reviewed it, who approved it, on what date, and **which exact
bytes** were approved. Two checks follow from that, and both must pass:

| Check | Method | What it does | Runs where |
| --- | --- | --- | --- |
| **State check** | M6 | A named person confirms that each required row is filled in, that the approver is the human Product Owner, and that the adviser's review is recorded by reference | Review of the change that would mark Phase 0 criteria 2–3 met |
| **Hash check** | M2 | Recomputes the SHA-256 of each content document named in §3 and fails when it differs from the approved hash in the same row, so an approved text cannot be edited afterwards without the approval visibly lapsing | A test or a documented manual run; the procedure is §5 |

A state check alone cannot detect that the approved paragraph was quietly rewritten; a hash check alone
cannot detect that no human ever approved anything. Criteria 2 and 3 require both.

## 2. The five responsibilities — none of them implies another

Reproduced from the decision record §8 so that a reader of this record alone cannot conflate them.

| # | Responsibility | Who holds it | What it authorises | State today |
| --- | --- | --- | --- | --- |
| 1 | **Content supplier** | the owner, once D-1 is answered | supplies operator facts and the draft text; authorises nothing | not supplied |
| 2 | **Qualified legal adviser** | unresolved; named by the owner | advises on legal accuracy and jurisdiction-specific requirements; **does not approve product content for publication** | no adviser identified, no review exists |
| 3 | **Product approver** | the human StrataLab Product Owner | approves the exact content version, by hash, for publication | no approval exists |
| 4 | **Implementation authority** | the Product Owner, at Phase 0 acceptance | the first change that creates a route | not granted |
| 5 | **Publication authority** | the Product Owner, at the Phase 2 release gate | making a route reachable on a public hostname | not reached; nothing is public |

Two consequences worth stating plainly, because they are the usual mistakes:

- An adviser's review is **not** a product approval. A legally reviewed text still needs the Product
  Owner's approval before it is published, and a product approval does not make a text legally
  sufficient.
- The M6 review of the route contract is **neither** of the above. It reviews a document about routes; it
  does not review legal text and it does not approve content.

## 3. Content under approval

One row per document that must exist before criteria 2 and 3 can be met. Documents for `/about`, the
terms and the privacy notice **do not exist yet** and are not created by this template: drafting them
requires D-1 and a qualified adviser, and inventing them is out of scope by design.

| # | Document | Serves | Supplier (name / date) | Adviser review (reference) | Product approval (approver / date) | Approved SHA-256 | State |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `DISCLAIMER.md` | the disclaimer statement linked from every page (criterion 2) | *not supplied* | *none* | *none* | — | **Unreviewed, unapproved.** The file exists in the repository; nothing about its wording has been reviewed or approved |
| 2 | about / operator identification text | `GET /about` (criterion 3) | *not supplied* | *none* | *none* | — | **Does not exist.** Requires D-1 |
| 3 | terms text | `GET /legal/terms` (criterion 3) | *not supplied* | *none* | *none* | — | **Does not exist.** Requires D-1 and an adviser |
| 4 | privacy notice text | `GET /legal/privacy` (criterion 3) | *not supplied* | *none* | *none* | — | **Does not exist.** Requires D-1 and an adviser |

**Not an approval, recorded so the check has a starting point:** the SHA-256 of `DISCLAIMER.md` as it
stands today is `518262f4b9e1436c81ec6060d09ff12438424c5f76ccdd299b9d05c750c15db3`. That is a fact about
the file, not an approved hash. It does not appear in the "Approved SHA-256" column and must not be moved
there by anyone who has not approved the text.

When a row is filled in, the approved hash is the SHA-256 of the exact document at the approved version,
and the document's path and version identifier go in the same row, so the check in §5 can find it.

## 4. What is deliberately not in this repository

- **No legal text.** Terms, privacy notice, imprint and identification wording are supplied by the owner
  with advice; none is drafted, paraphrased or invented here.
- **No personal data.** No private address, phone number, personal email, tax identifier, registration
  number or signature is recorded here. If an identification duty requires such details, they live where
  the operator publishes them and this record cites the page, not the data.
- **No adviser identity beyond a reference.** A review is cited by document reference and date; the
  adviser's contact details do not belong in a public repository.
- **No approval that has not happened.** No date, no name, no hash and no state in §3 has been
  pre-filled.

## 5. How the hash check runs

Documented here so it does not have to be re-invented at review time, and so that the check is the same
one the roadmap names (Phase 0 criteria 2–3, method M2).

The procedure is fixed; its **input list is §3, and it grows as rows do**. Nothing in it is hard-coded
to one filename, and nothing in it treats a computable hash as an approval.

| Step | What it does | Failure condition |
| --- | --- | --- |
| 1 — select | Take every row of §3 whose "Product approval" column is not `*none*`. That is the set of documents claiming an approval | A row claims an approval but its "Approved SHA-256" is `—`: **fail**, an approval without a hash cannot be checked |
| 2 — hash | Recompute the SHA-256 of every file named in the selected rows, from the repository root | A listed file is missing: **fail** |
| 3 — compare | Compare each computed hash with the approved hash in the same row | Any difference: **fail** — the approved text is not the text in the repository, the approval has lapsed, and the row returns to `*none*` until the changed text is approved again |

The command below performs step 2 for **every** document named in §3, including rows that are not
approved. It derives its list from the table rather than from a hard-coded filename, so supplying and
approving a new legal document means filling in its row — not editing the procedure.

```bash
cd "$(git rev-parse --show-toplevel)"
for f in $(sed -n 's/^| [0-9]* | `\([^`]*\.md\)`.*/\1/p' docs/product/legal-content-approval.md); do
  printf '%s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$f"
done
```

Run today, that prints exactly one line — the hash of `DISCLAIMER.md`, which is **not** an approved hash
and which steps 1 and 3 exclude, because row 1 carries `*none*` in the approval column. When rows 2–4
acquire real filenames they appear in the same output without any change to the command. A hash that
appears in the output is a fact about a file; only the §3 approval column and steps 1 and 3 turn it into
an approval, and nothing else in this record or any commit can do that.

## 6. Cross-references

- Roadmap §11 Phase 0, criteria 2 and 3 (the requirements). Roadmap Appendix A.7 (`N4`: why this
  artefact exists).
- Roadmap §8.2 stages 2 and 5 and §8.2.4 (approval of the words vs the act of linking and publishing).
- Decision record §2.3 (the five stages), §6 (criteria state), §8 (the five responsibilities and the
  sign-off table).
- Claims register: the "not a licence to publish" clause.
- ADR 0006: the deployment and header decisions this record does not touch.

## 7. Change control

This record may be edited only to record real events: a supplier named, an adviser's review cited, an
approval given, a hash recorded, a lapse recorded. It may **not** be edited to describe an approval as
more advanced than it is, and no commit, review, agent or template may fill in a row on the owner's
behalf. If a row is filled in without the underlying act, the record is false and the criterion it
evidences is not met regardless of what the table says.
