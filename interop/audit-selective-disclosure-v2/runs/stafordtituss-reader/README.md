# Independent reader run: `stafordtituss-reader`

This folder holds an independent run against revision 2 of the AUDIT
selective-disclosure corpus, pinned at
`0e1a498b83d3d4314c90669b5ec0ac106e6efa42`
(`interop/audit-selective-disclosure-v2`), for
[mirjak/audit-bof-preparation#82](https://github.com/mirjak/audit-bof-preparation/issues/82).
It sits in its own folder and changes nothing in the corpus.

## What the reader is

`reader.py` is a new Python reader written clean-room from the byte and
verdict rules in the archive's `README.md`, revision 2. `verify-python.txt`
and `verify-node.txt` were not opened or run. It uses the Python standard
library only, including an Ed25519 verifier written from RFC 8032.

The original reader described in the 7 December email thread was written
in the v1 era and could not be found. **This is not that reader.** It is a
new one, and the v1-era results it produced are not reproduced here.

**Whose assertion of the link it relies on.** The reader checks the approval
against `keys/approver.pem` and the observation and binding against
`keys/observer.pem`. The link between an approval and an observation rests
solely on the observer's signed binding. The reader relies on the observer's
assertion that its observation concerns the approval named by digest, and on
the approver only for the approved value. Every report states this in its
`relies_on` field.

## How it was run

The archive's SHA-256 was checked against the pinned value
(`02dbe5e5…3e903c`), all 123 `SHA256SUMS` lines checked OK, and the archive's
`expected.json` is byte-identical to the published one (SHA-256
`6b510e79a89177a4b4009504d5d6517af4cc2bed4e6a9cff2888c29da7eb1051`, also
recorded in `report-v2.json` as `comparison.expected_sha256`).

```sh
python3 -I make_edge_cases.py --out edge-cases
python3 -I reader.py <extracted archive> --out report-v2.json
python3 -I reader.py edge-cases --out report-edge.json
```

## Result on v2

| | |
|---|---|
| Cases | 20 |
| Agree with `expected.json` | 20 |
| Disagree | 0 |

Every field `expected.json` pins (signature statuses, binding result,
verdict, and the `target_sha256`/`supplied_sha256` pairs for the three
`unrelated-binding` cases) matches. The reader also writes a `notes` field
with its own reasons. That field is not part of the comparison.

## The nine edge cases

`edge-cases/` holds nine cases rebuilt from the descriptions in the 7
December email. They do **not** reuse the corpus's own signed files: they are
self-contained, with their own synthetic records and two Ed25519 test keys
derived from fixed seeds in `make_edge_cases.py` (test use only). They use
the corpus layout, so any reader can run on them.

`edge-cases/expected.json` gives each case's verdict under the v2 rules,
`edge-cases/rationale.json` cites the rule each one turns on, and
`edge-cases/expected-v1.json` keeps the v1 verdicts separate.

| Case (`edge/…`) | v2 verdict | Binding | v2 rule it turns on | v1 verdict |
|---|---|---|---|---|
| `json-without-signature` | `invalid_evidence` | `unchecked` | incomplete payload/signature pair | same |
| `signature-without-json` | `invalid_evidence` | `unchecked` | incomplete payload/signature pair | same |
| `signature-65-bytes` | `invalid_evidence` | `unchecked` | signatures are 64-byte Ed25519; invalid signature | same |
| `approval-withheld` | `indeterminate` | `missing_record` | missing referenced record, supplied evidence valid | same |
| `context-only` | `indeterminate` | `missing` | missing binding, nothing supplied invalid | same |
| `binding-withheld-bad-signature` | `invalid_evidence` | `missing` | invalid signature; `indeterminate` only "when the supplied evidence is valid" | same |
| `binding-from-other-scenario` | `indeterminate` | `unrelated` | authentic binding naming a different record; both mismatches shown | **`invalid_evidence`** |
| `observation-as-approval` | `invalid_evidence` | `unchecked` | fails against the approver key; invalid signature | same |
| `unrelated-file-added` | `matches_approval` | `verified` | comparison uses only the signed records and keys | same |

The reader agrees with these expectations on 9 of 9. Because the same person
wrote the reader and derived the expectations, that agreement only shows the
two are consistent with each other. The cases are useful to other readers.

The v1 column is derived from the v2 README's statement that only the
unrelated-binding verdicts changed between v1 and v2. It is not from a v1
run. No v1 corpus results are included here.

## Disagreements and rule points

There are **no disagreements** with the pinned v2 `expected.json`.

Two points where the v2 README does not settle an output, both in the edge
cases rather than the corpus:

1. **Binding status when a referenced record is missing** (`approval-withheld`).
   The rules give the verdict (`indeterminate`) but name no binding status for
   a present, valid binding whose referenced record is absent. This reader
   reports `missing_record` and lists the absent record in `missing_records`.
   Another reader could equally report `missing` or `unchecked`.
2. **Binding status when the binding is absent and other evidence is invalid**
   (`binding-withheld-bad-signature`). The corpus uses `unchecked` when a
   binding is present but not evaluated. This reader reports `missing`
   because none was supplied. The verdict, `invalid_evidence`, is not in
   doubt.

The reader also applies record-format checks the README implies but does not
spell out: exactly the listed fields, no byte order mark, no duplicate
names, `kind` equal to the item, and lowercase 64-hex digests. None of the
20 cases depends on them.

## Licence

Code and data in this folder are offered under the licence of the folder it
is added to (Apache-2.0 for reference files and tooling, per
`CONTRIBUTING.md`).

## Context mode (for the proposed context tests; not yet run on them)

`reader.py` also appraises one case under a declared relying context, for
`proposals/context-tests` as amended in 58dd094. The reader applies the
context's rules itself. No wrapper or adapter is involved.

```
python3 -I reader.py CORPUS_DIR \
  --context proposals/context-tests/cases/context/<case>/relying-context.json \
  --evidence proposals/context-tests/cases/context/<case>/evidence.json \
  --id context/<case> --out REPORT.json
```

For the explicit-context baseline, pass `--context
proposals/context-tests/baseline-context.json` with the same
`evidence.json`, since both controls pin the same six files, and
`--id baseline/deployment-limited-context`.

Order of evaluation:

1. **Context checked first.** The context must be complete, with
   `kind: relying_context`. Every standing entry must be `accepted` or
   `not_accepted`, and every independence member must be present. The
   profile must be `observer-approver-control-v1`. The key digests must
   match `keys/*.pem`. A missing member, an unknown profile or a supplied
   basis (for which this reader has no acceptance rule) is a **run
   limitation** (`unsupported_context`, exit 3), with no audit verdict.
2. **Evidence resolved by reference.** The six pinned files are read from
   `cases/<base_case>/`, and each must match its pinned SHA-256. Any
   mismatch is a run limitation (`evidence_reference_unresolved`).
3. **v2 evidence checks, unchanged.** Signatures, record format, binding
   and subject are checked, and the verified records are kept internally.
   The values are not compared at this step. An evidence finding (for
   example `invalid_evidence`) stands. The context neither repairs nor
   overrides it, and `relation_appraisal` is `not_performed`. The row
   keeps the same detail the default mode reports: the target and supplied
   digests when the binding names a different record, and the missing
   records when one is withheld.
4. **Relation.** This runs only if the binding is verified.
   `link_standing_not_accepted` applies if the observer's link assertion
   is not accepted. `independence_basis_absent` applies if independence is
   required and `basis` is null. Either one makes the relation
   `not_established`. An absent basis is a missing premise, not evidence
   of dependence.
5. **Values.** `compare_values()` is the only place the approved and
   observed values are compared. In context mode it is called only when the
   relation is established, and only if the approver's standing for the
   approved value and the observer's standing for the observation are both
   accepted. Otherwise it is never called, `value_comparison` is
   `not_performed` and the verdict is `indeterminate`. (At 3c5295b the
   comparison already ran inside the v2 step and its result was reused or
   withheld; Mikhail Sergeev pointed this out, and the order is now as
   described here.)

Each row records `context_sha256` and `evidence_ref_sha256`, the
`base_case`, and `applied_rules`: the rules actually applied, in order.
Those show the context was used, not only logged.

**What was run.** The 20 corpus cases and the nine edge cases give the
same results as `report-v2.json` and `report-edge.json`, so the default
mode is unchanged. Context mode was tested only on contexts and bases
outside the three proposed rows:
- both diagnostics together;
- approved-value standing withdrawn;
- `different-value` and `full` under full standing;
- a bad signature under a withdrawn link;
- five run-limitation inputs.

`test_comparison_order.py` checks the order itself, not only the final row.
It wraps `compare_values()` with a call counter and appraises one synthetic,
non-study case (`edge/unrelated-file-added`, from the test seeds above)
under five contexts. With all standings accepted it is called once. With
the link standing withdrawn, independence required with no basis, or
either value standing withdrawn, it is called zero times. The default v2
mode still calls it once and gives the same verdict.

```
python3 -I test_comparison_order.py
```

The baseline and the two controls were left unrun here so they could be
pinned first, as agreed.

### External replay (Laurent Lemonnier)

Laurent Lemonnier pinned `d1461ebbc34608f0544138ee31bc013fa3baf328` and ran
the three rows against this reader offline. All 21 fields agreed with his
separately held expectations. The baseline gave `matches_approval` and
`equal`. The two controls gave `indeterminate`, with
`link_standing_not_accepted` and `independence_basis_absent`, and both
skipped value comparison. The three signatures and the binding verified in
all three rows. The call-count test recorded zero comparisons on each of the
four denials, and the 20-case and nine-case reports reproduced byte for byte.

This is an external replay of this reader, not a second implementation. A
second implementation of the context checks is still open.
