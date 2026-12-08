# DOID

The Human Disease Ontology, as Mondo takes it in. Built with mondo-source's shared rules
(`make`, `make bundle`, `make validate`, `make refresh`; see the
[top-level README](../../README.md)).

## The source

`http://purl.obolibrary.org/obo/doid.owl`, the same file mondo-ingest mirrors. DOID is
written the OBO way, so the shared queries read its labels, definitions, synonyms,
parents, subsets, obsoletions and replacements as they are.

## What's DOID's own

| File | What it does |
|---|---|
| `sparql/01-mark-in-scope.ru` | the scope: every class in DOID's namespace |
| `sparql/mappings.rq` | DOID's xrefs and its own SKOS mappings |
| `doid.metadata.sssom.yml` | what the SSSOM file says of itself beyond the defaults: a description, mondo-ingest's licence and creator for it |

Everything else comes from mondo-source's shared queries. `STRIP_BRACKETS` is on, as
mondo-ingest runs its bracket rule on DOID.

How the two queries read DOID:

- **Obsolete classes are terms.** mondo-ingest's scope is what is under disease
  (`DOID:4`), and an obsolete class has no parent, so its component leaves them out. Its
  reports of mappings to deprecated terms still read them, through the annotations the
  component keeps on classes it has removed. Here they are deprecated terms, with
  `replaced_by` or `consider` where DOID gives one.
- **An xref is a mapping with the predicate `oboInOwl:hasDbXref`.** Those with four
  prefixes are left out, as mondo-ingest's `rm_xref_by_prefix.ru` removes them
  (`SNOMEDCT_US_`, `UMLS_ICD9CM_2005_AUI:`, `IMDRF:`, `url:`).
- **DOID's own SKOS mappings are taken as stated**, SNOMED CT ones included.
- **Only what DOID states.** mondo-ingest also reads a term's only OMIM xref as an
  exact match, if the term isn't deprecated (`fix_make_omim_exact.ru`), so that its
  lexical matching, which reads exact matches and not xrefs, can use them. That is
  Mondo's inference and not DOID's statement, so it isn't made here. The xrefs it is
  made from are all in the release.
- **Targets are standardised by `prefixes.yaml`**, where DOID's spellings (`MIM`, `NCI`,
  `ORDO`, `UMLS_CUI`, `MEDDRA`) are synonyms of mondo-ingest's prefixes. The query
  itself turns `MIM:PS...` into `OMIMPS:` and a dated SNOMED CT prefix
  (`SNOMEDCT_US_2023_03_01`) into `SCTID`.

The build, with validation, takes about a minute.

## What comes out

For the release of 2026-10-29: 14,939 terms.

- 12,419 current terms and 2,520 deprecated ones (35 with `replaced_by`, 2 with
  `consider`).
- 10,769 definitions; 17,635 parent edges; 11,105 memberships of 19 subsets.
- 36,646 synonyms: DOID's 23,058 in four scopes, 4,355 of them typed as acronyms
  (`OMO:0003012`), and the 13,588 Mondo makes from labels.
- 36,367 mappings: 34,286 xrefs, 1,787 exact matches, 294 broad, narrow, close or
  related ones.

## Verified against mondo-ingest

Compared with mondo-ingest's `components/doid.db` and `mappings/doid.sssom.tsv` of
2026-11-17, built from the same download.

| Facet | Result |
|---|---|
| Classes | The component's 12,420, plus 2,519 obsolete ones |
| Labels, parents (17,635) | Identical |
| Synonyms, in each of the four scopes (32,451) | Identical |
| Mappings | The 41,859 rows of `doid.sssom.tsv` with a DOID subject, less the 5,504 that only Mondo's OMIM rule makes, plus 12 |
| Definitions | The component's 1,719, plus 8,431 |
| Subsets | The component has none; 10,645 memberships here on its classes |

The differences are on mondo-ingest's side
([MONDO-INGEST-BUGS.md](MONDO-INGEST-BUGS.md)):

- **8,431 definitions are missing from the component**: every one DOID gives an
  evidence code (bug 1).
- **All of DOID's subsets are missing from it** (bug 2).
- **12 of DOID's own SKOS mappings are missing from `doid.sssom.tsv`**: 11 to OMIM
  entries and series, whose prefix DOID writes as `MIM`, and one to SNOMED CT with a
  dated prefix (bug 3).

The 5,504 are exact matches to OMIM entries (5,227) and series (277) that DOID doesn't
state: mondo-ingest's rule makes 6,041, and DOID states 537 of those itself.

`doid.sssom.tsv` also has 394 rows whose subject isn't a DOID term (`CHEBI:16716`
benzene): xrefs on classes DOID imports. They aren't taken in here.

## Findings about DOID

- **Mondo's mappings to DOID are almost all current.** Of its 11,962 exact matches
  (2026-11-17), 21 are to deprecated terms: 7 with a `replaced_by`, 1 with a `consider`,
  13 with neither. None is to an identifier DOID doesn't have.
- **A merged term survives only as an alternative id.** DOID gives 1,743
  `hasAlternativeId`s, 1,605 of which aren't classes any more. They are not taken in,
  here or by mondo-ingest. Mondo maps to none of them.
- **mondo-ingest's rare-disease subset for DOID reads `DO_rare_slim` from the mirror**
  (`doid-rare.robot.tsv`), because its component has no subsets.
