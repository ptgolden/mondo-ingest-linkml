# ICD10CM

ICD-10-CM, the US clinical modification of ICD-10, as Mondo takes it in. Built with
mondo-source's shared rules (`make`, `make bundle`, `make validate`, `make refresh`; see
the [top-level README](../../README.md)).

## The source

BioPortal's RDF of ICD-10-CM, which BioPortal converts from UMLS with `umls2rdf`. It is
not published by the maintainers of ICD-10-CM. Turtle, 52 MB, 97,903 classes: chapters,
blocks and codes, each with a `skos:prefLabel`, one parent, and sometimes
`skos:altLabel`s.

mondo-ingest pins one submission, 27, which is UMLS 2024AB. So does the Makefile here.

**The download needs a BioPortal API key**, in the environment as `BIOPORTAL_API_KEY`.
The Makefile sends it in a header (`CURL_OPTIONS`) and not in `SOURCE_URL`, which is
published in the release's metadata. That rule has not been run against BioPortal: this
was built from the file mondo-ingest had downloaded.

## What's ICD10CM's own

| File | What it does |
|---|---|
| `sparql/01-mark-in-scope.ru` | the scope: every class in the ICD10CM namespace, as in mondo-ingest's `icd10cm-relevant-signature.sparql` |

Everything else is shared. The label and the synonyms are read through the shared
property map (`skos:prefLabel`, `skos:altLabel`); `STRIP_BRACKETS` is on, as mondo-ingest
runs its bracket rule on ICD10CM.

The build, with validation, takes about two and a half minutes and 2.6 GB at its peak.

## What comes out

For 2024AB: 97,903 terms.

- Every term has a label; 97,880 have a parent. The 22 chapters have none, nor does
  `ICD10CM:ICD-10-CM`, a node for the tabular list itself.
- 113,818 synonyms, all exact: 13,492 from ICD-10-CM, the 97,903 Mondo makes from
  labels, and 2,423 more with a final bracket stripped.
- No definitions, mappings, subsets or deprecated terms.

## Verified against mondo-ingest

Compared with mondo-ingest's `components/icd10cm.db` and its signature reports of
2026-11-17, built from the same download.

| Facet | Result |
|---|---|
| Classes (97,903), labels, parents (97,880) | Identical |
| Exact synonyms (113,818) | Identical |
| Mirror and component signatures | Identical |

Nothing differs. BioPortal's file annotates no axioms, so the property filter that loses
content from NCIT and DOID has nothing to remove here.

## Findings about ICD10CM

- **Four of Mondo's 2,099 exact matches to ICD10CM aren't in this version**
  (2026-11-17): `E00-E90`, `I10-I16`, `Q87.88` and `QA0.0142`.
- **BioPortal gives every code its UMLS identifiers** (`umls:cui`, 109,564 on the 97,903
  classes). mondo-ingest removes the property, and they aren't taken in here.
- **ICD-10-CM's coding notes aren't taken in** either (`EXCLUDES1`, `EXCLUDES2`,
  `CODE_FIRST`, `USE_ADDITIONAL`, about 5,300 in all). mondo-ingest removes them when it
  mirrors the file.
