# Proposed context tests for revision 2 (not run)

**Status: proposal for agreement. Nothing here has been run.** No reader,
including `runs/stafordtituss-reader/reader.py`, has been run on these
cases. The expected findings are declared so they can be agreed before
anyone runs anything.

Both controls were proposed by Mikhail Sergeev: a relying context in which
the observer's assertion of the link has no accepted standing, and one with
an explicit independence requirement whose basis is absent. As he put it,
they "would need declared context inputs and agreed expectations before a
new run". This folder drafts both.

Nothing in the corpus, the 20 published cases, the nine edge cases or any
reader changes.

## What a context test is

A context test changes only the declared relying context, never the
evidence. Both cases reuse the six signed files of `deployment/limited` byte
for byte, by reference (`evidence.json` pins the archive, the commit and
each file's SHA-256). The only new input is a `relying-context.json` per
case.

`baseline-context.json` writes out the standing the v2 README already
assumes: the approver is relied on for the approved value, and the observer
for the observation and the claimed association. It also declares a proposed
local independence profile, with `required: false` and `basis: null`. The
same profile, roles and absent basis are declared in both controls. Each
control changes one policy condition, listed in `changes_from_baseline`.

The historical `deployment/limited` verdict is `matches_approval` under the
pinned v2 rules. The explicit-context baseline and its added report fields
are proposed controls, not a report of an additional historical run.

`deployment/limited` is the base rather than `full` so that the corpus's
`context.txt` (withheld unrelated context) does not appear beside the new,
unrelated meaning of "context".

```
proposals/context-tests/
  baseline-context.json
  expected.json        proposed findings, per dimension
  rationale.json       one paragraph per case
  cases/context/observer-standing-not-accepted/{relying-context.json, evidence.json}
  cases/context/independence-basis-absent/{relying-context.json, evidence.json}
```

## Proposed findings

The report keeps four questions apart: a signature check, whether the
binding's digests match the pair, whether the relation is established in
this relying context, and whether the values match. The fields
`relation`, `relation_appraisal`, `value_comparison` and `diagnostics` are
proposed additions to the report contract. The existing fields keep their
v2 meaning.

| | `deployment/limited` (baseline, for comparison) | `context/observer-standing-not-accepted` | `context/independence-basis-absent` |
|---|---|---|---|
| Context change | none | observer's `link_assertion`: `not_accepted` | `independence.required`: `false` -> `true`; profile and `basis: null` unchanged |
| `signatures` | all `valid` | all `valid` | all `valid` |
| `binding` | `verified` | `verified` | `verified` |
| `relation` | `established` | `not_established` | `not_established` |
| `relation_appraisal` | `performed` | `performed` | `performed` |
| `value_comparison` | `equal` | `not_performed` | `not_performed` |
| `diagnostics` | none | `link_standing_not_accepted` | `independence_basis_absent` |
| `verdict` | `matches_approval` | `indeterminate` | `indeterminate` |

The baseline column's new fields are shown only for contrast. They are not
proposed as changes to the pinned `expected.json`.

The proposed interpretation has two invariants within this declared
validation scope:

- No accepted standing for the only supplied link assertion, or no accepted
  basis for an active independence requirement, cannot establish the
  relation and cannot yield `matches_approval`. An absent basis when
  independence is not required does not itself block the baseline.
- These context changes do not invalidate the unchanged well-formed
  evidence. An invalid signature in a required presented evidence item
  remains `invalid_evidence` under the current corpus contract. This is
  not a new rule for arbitrary unrelated files outside that scope.

`binding: verified` reports the required evidence checks and digest binding
for the supplied pair. It does not itself establish standing, independence
or the truth of the asserted relation. `relation: not_established` means
that this view and relying context do not establish the relation. It is
not `not_linked` and does not assert that the pair concerns different
operations. `relation_appraisal: performed` is an expected output from a
context-capable reader after applying the policy; nothing here says such a
reader has already been run.

## Proposed dispositions, still to agree

1. **Value comparison.** Keep `not_performed` when the relation is not
   established. Comparing two strings separately may be useful, but it
   must not populate the audit value-comparison field for an unestablished
   pair. No extra string-comparison field is needed for these two controls.
2. **Verdict label.** Keep the existing `indeterminate`. Preserve the reason
   in `diagnostics`; no new top-level semantic verdict is needed here.
3. **Diagnostics.** Keep `link_standing_not_accepted` and
   `independence_basis_absent` as a list in `diagnostics`. Keep `binding`
   reserved for its evidence-check meaning. The earlier `missing_record`
   and `missing` choices are a separate common-contract disposition.
4. **Relation appraisal.** Keep `performed` for a context-capable reader
   that applies these rules and reaches the stated unresolved finding.
   An unsupported or unfinished run must be reported separately, without
   manufacturing a semantic verdict for the case.
5. **Independence.** Use the narrow local profile defined below. Keep the
   same complete independence object in all three contexts; only
   `required` changes for the independence control. Keep explicit `null`
   for the absent accepted basis. Missing required members and unknown
   profile identifiers must not silently default to this interpretation.
6. **Evidence references.** Keep the pinned archive, commit and six file
   hashes. Resolve them deterministically before evaluation. The relying
   context is a required appraisal input, not an ignorable evidence file.
   A reader that does not support it reports a run/capability diagnostic
   such as `unsupported_context` and no audit verdict. This is distinct
   from a supported appraisal returning `indeterminate`.
7. **Scope.** Start with deployment only, alongside the unchanged-evidence
   baseline. Keep the 20 corpus cases, nine authored edge cases and two
   proposed context controls as separate result groups. Add insurance or
   refund only if a distinct scope rule needs testing.

## Local independence profile (proposal)

`observer-approver-control-v1` is a local experimental policy identifier,
not an AMEP profile or a generally accepted definition of independence.
It applies only to the exact approval/observation pair and binding named
by `evidence.json`, under the keys and standing in the relying context.

The requested predicate is separation of administrative and operational
control between the approver role and the observer's recording and
binding-signing paths, including any acquisition source used for those
records. Neither the approver's controller nor a common controller may
control both sides for this purpose. The relevant time is the creation of
the exact referenced observation and binding. These fixtures contain no
trusted wall-clock evidence, and this profile invents no calendar time.

This is a declared relying-party requirement, not a fact proved by the
synthetic keys. It neither introduces an actor role nor establishes the
observer's independence from the operator of the observed operation.
The broader actor/source question needs its own role model and cases.

The profile and active requirement come from the relying context. A
positive basis would need an explicitly accepted policy premise or
identified supporting evidence, bound to the same roles, pair and time
scope, with the relying party's acceptance rule stated. A signed assertion
would need an accepted authority and would not validate itself. Positive
and conflicting-basis cases are outside this first two-control proposal.

Here, `basis: null` means no accepted supporting basis is supplied in the
declared context or referenced evidence view. It does not mean that the
parties are dependent, that a search was complete, or that no basis exists
elsewhere. Distinct keys alone supply no such basis. In the baseline and
standing control, `required: false` makes the missing basis non-blocking.
In the independence control, `required: true` makes the same absence a
missing premise, with `independence_basis_absent` and `indeterminate`.

AMEP Section 12.5.3 addresses a different predicate: an attested key's
records relative to its operator for a particular invocation, subject to
TCB, freshness and resource-side enforcement conditions. Section 12.5.1
separately addresses the acquisition source and control when a record was
made. Neither supplies this observer/approver premise automatically. Any
later AMEP example needs an explicit mapping to the declared question.

## Before a comparison run

Agree this proposal and the report fields and comparison rules for the
explicit-context baseline and these two controls first. Pin the context
files, profile text, keys, evidence references, expected findings and
their rationale together in a dated manifest. Keep expected outputs with
the comparison step; they are not appraisal evidence. A wider hackathon
case/report-contract candidate is a separate proposal; acceptance of that
wider campaign is not a prerequisite for this initial comparison run.
Record which rules, expected results, current and earlier readers, shared
libraries and tools each implementer could access. Published expectations
do not make a run outcome-blind. Preserve every raw output and unresolved
disagreement before assigning a cause. Corrections create a new revision;
historical inputs and results remain unchanged.

## Licence

Offered under the licence of the folder it is added to (Apache-2.0 for
reference files and tooling, per `CONTRIBUTING.md`).
