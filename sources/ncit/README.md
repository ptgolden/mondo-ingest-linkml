# NCIT

The NCI Thesaurus (OBO Edition), as Mondo takes it in. Built with mondo-source's shared
rules (`make`, `make bundle`, `make validate`, `make refresh`; see the
[top-level README](../../README.md)).

## The source

`http://purl.obolibrary.org/obo/ncit.owl`: 812 MB of RDF/XML, 10.8 million triples, about
204,000 classes. Mondo takes in two branches of it: Neoplasm (C3262) and Non-Human or
Experimental Organism Neoplasm by Organism (C134533).

The OBO Edition already writes its synonyms, definitions and subsets with the usual
OBO properties, so nothing has to be rewritten before the shared queries read it.

## What's NCIT's own

| File | What it does |
|---|---|
| `sparql/01-mark-in-scope.ru` | the scope: the two branches, as in mondo-ingest's `ncit-relevant-signature.sparql`, and the parents their classes have outside them |
| `sparql/parents.rq` | replaces the shared query: a parent outside the branches gets no parents of its own |
| `sparql/subsets.rq` | `oboInOwl:inSubset`, as it stands |
| `ncit.metadata.sssom.yml` | SSSOM metadata for the empty mapping set |

Labels, definitions, synonyms and the release metadata come from mondo-source's shared
queries. No `STRIP_BRACKETS`: mondo-ingest doesn't run its bracket rule on NCIT.

The whole build, with validation, takes about 75 seconds and 3.9 GB at its peak.

## What comes out

For NCIT 26.02d: 17,420 terms.

- 17,191 classes in the two branches.
- 229 parents from outside them (`C107377` Musculoskeletal Disorder, for one), with their
  labels, definitions, synonyms and subsets, and no parents.
- 15,790 definitions; 57,038 synonyms from NCIT and the 17,420 Mondo makes from the
  labels; 30,567 parent edges; 32,517 subset memberships in 263 subsets.
- No mappings, no deprecated terms.

## Verified against mondo-ingest

Compared with mondo-ingest's `components/ncit.db` of 2026-11-17, built from the same
download.

| Facet | Result |
|---|---|
| Classes | The component's 17,453 less 33 (below) |
| Labels (17,420), parents (30,567) | Identical |
| Definitions | The component's 15,772, plus 18 |
| Exact synonyms | The component's 55,492, plus 1,546 |
| Subsets | The component's 31,904, plus 613 |
| Deprecated, xrefs | None on either side |

The differences, all in mondo-ingest's component:

- **1,546 synonyms and 18 definitions are missing from it.** NCIT annotates some
  synonym axioms with a source code (P385) or subsource (P386), and some definitions
  with an attribution (P381). The recipe drops three kinds of axiom annotation by name,
  then removes every axiom that mentions a property not in `config/properties.txt`,
  which takes these synonyms and definitions with it. A synonym survives only if
  another of its axioms has neither annotation.
- **613 memberships of `ncit#oncotree_slim` are missing from it.** The same step:
  that subset is declared as an annotation property, where NCIT's other subsets are
  classes.
- **33 classes are in it that aren't terms here.** They are outside the branches and
  are not parents of anything in them (`C3056` Castleman Disease, `C38640` Neoplastic
  B-Lymphocyte). They are in the component because a logical definition, theirs or a
  branch class's, mentions both.
- **It has 210,009 labels and 617,089 synonyms on NCIT classes**, most on classes it
  doesn't contain, as with ORDO's genes. `ncit_mapping_status.tsv` has 209,933 rows
  for that reason.

**Reasoning adds four parents in the branches.** The schema has no slot for NCIT's
equivalence axioms, and mondo-ingest reasons over the merged components before its
subclass sync reads them. In its `mondo-ingest.db` no asserted parent is gone, and the
reasoner adds 49 edges. 45 are between classes outside the branches. The other four
give a class in a branch (`C3471` AIDS-Related Lymphoma, `C150678`, `C39578`, `C7232`)
the parent `C150672` Immunodeficiency-Related Lymphoproliferative Disorder, which is
outside them. Those four are not here. Mondo maps none of the four classes, so no row
of the subclass sync's reports depends on them today.

## Findings about NCIT

- **Mondo maps more of NCIT than it takes in.** Of Mondo's 7,312 exact matches to NCIT
  (2026-11-17), 3,660 are to classes in the two branches, 150 to the parents outside
  them, and 3,502 to classes that aren't in mondo-ingest's component at all.
- **The parents outside the branches matter to the subclass sync.** 108 of the 3,921
  confirmed rows in mondo-ingest's `ncit.subclass.confirmed.robot.tsv`, and 9 of the
  546 added ones, involve one of them.
- **NCIT marks an obsolete concept with P310**, not `owl:deprecated`: 256 classes in the
  branches have the status `Obsolete_Concept`. mondo-ingest doesn't read it, and neither
  does this.
- **NCIT has UMLS identifiers that aren't taken in**: P207 on 9,624 classes in the
  branches. mondo-ingest removes the property.
