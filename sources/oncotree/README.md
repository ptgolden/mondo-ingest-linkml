# OncoTree

Memorial Sloan Kettering's classification of cancer types, as Mondo would take it in.
Built with mondo-source's shared rules (`make`, `make validate`, `make refresh`; see the
[top-level README](../../README.md)). There is no `make bundle`: OncoTree has no mirror,
and mondo-ingest doesn't take it in.

## The source

OncoTree isn't RDF. Its API gives two JSON documents:

- `/api/tumorTypes?version=...`: one version of the tree, as a list of tumor types. Each
  has a code, a name, its parent's code, and references to NCI Thesaurus and UMLS.
- `/api/versions`: the versions, each with its release date.

The version built is `oncotree_latest_stable`. The release's metadata names the dated
version released the same day, which is the name it stays available under.

## What's OncoTree's own

| File | What it does |
|---|---|
| `Makefile` | the two URLs, the rules that download them, and the rule that runs `extract.py` |
| `extract.py` | reads the two documents and writes the extract that `mondo-source finalize` takes |
| `test_oncotree.py` | its tests |
| `oncotree.metadata.sssom.yml` | a description for its SSSOM file |

Everything after the extract is mondo-source's: the checks, Mondo's synonym from each
label, the YAML, and the SSSOM and OWL renderings.

How `extract.py` reads OncoTree:

- **The root isn't a term.** `TISSUE` is the parent of the top-level tumor types but
  isn't one itself, so they have no parent.
- **A retired code is a deprecated term with no label.** OncoTree keeps no record of a
  retired code except on the tumor type that took over from it (`history`, `precursors`),
  and doesn't say what it was called. One successor gives `replaced_by`; several give
  `consider`. A code under `revocations` was never valid and points nowhere.
- **A reference is an xref.** OncoTree doesn't say how close a reference to NCI Thesaurus
  or UMLS is, so each is a mapping with the predicate `oboInOwl:hasDbXref` and the
  justification `semapv:UnspecifiedMatching`.
- **Not taken in:** `mainType`, `tissue`, `level` and `color`.

## What comes out

For `oncotree_2026_11_20`: 913 terms.

- 898 tumor types, 32 of them top-level. Each has the one synonym Mondo makes from its
  label.
- 15 retired codes: 14 with `replaced_by`, and `ALL` with two terms to `consider`.
- 1,360 mappings: 667 to NCI Thesaurus and 693 to UMLS.

## Findings about OncoTree

- In this version every retired code comes from `precursors`. `history` and
  `revocations` are empty.
- One precursor, `PTCL`, is also a current code, so it gets no retired term.
- Two UMLS identifiers end in a space (on `GCB` and `MIDD`). `extract.py` strips them.
- `ONCOTREE` has no IRI prefix of its own. The one in `prefixes.yaml` is the placeholder
  Mondo's SSSOM configuration uses.
- OncoTree's site states no licence.
- Of Mondo's 558 `ONCOTREE:` xrefs (checked 2026-11-25):
  - 548 are current codes;
  - 6 are retired codes with a replacement here (`DIPG`, `AASTR`, `AODG`, `OAST`,
    `AOAST`, `GBM`);
  - 4 aren't OncoTree codes (`HEADNECK`, `MDS%2FMPN`, `TMT`, `PCT`).

  350 current codes have no Mondo xref.
