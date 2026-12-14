# Bugs found in mondo-ingest's NCIT output

Found while reproducing mondo-ingest's NCIT component in this repo. "mondo-ingest's
output" means the `components/ncit.owl` built for its data release of 2026-11-17, from
NCIT 26.02d; the code is mondo-ingest@430eb0b. This repo's NCIT was built from the same
download.

All three come from the last steps of one recipe (`mondo-ingest.Makefile`,
`$(COMPONENTSDIR)/ncit.owl`):

```
remove -T $(TMPDIR)/ncit_relevant_signature.txt --select complement --select "classes individuals" --trim false \
    --drop-axiom-annotations NCIT:P378 \
    --drop-axiom-annotations NCIT:P383 \
    --drop-axiom-annotations NCIT:P384 \
remove -T config/properties.txt --select complement --select properties --trim true \
```

The second `remove` is a property filter: every property not listed in
`config/properties.txt` goes. With `--trim true`, ROBOT removes with it every axiom that
mentions such a property, and an axiom's annotations count as mentions.

## 1. Synonyms and definitions are removed with their annotations

1,546 exact synonyms and 18 definitions that NCIT states of classes in the component are
not in it.

NCIT annotates a synonym with up to four things: its term type (P383), its source
(P384), the source's code for it (P385) and a subsource (P386). On `NCIT:C100093`:

```
hasExactSynonym "Nongerminomatous GCT - CNS"
    P383 "SY"
    P384 "CTEP"
    P385 "10065853"
    P386 "SDC"
```

**Cause:** the first `remove` strips P383 and P384 from the axiom, so that the synonym
survives the filter. It doesn't strip P385 or P386. The axiom still mentions a property
that isn't in `config/properties.txt`, so the filter removes the whole axiom, synonym
included. In the component, `C100093` has one synonym left, the one whose axiom had no
source code.

Definitions go the same way. P378 (the definition's source) is stripped; P381 (its
attribution) is not.

**Scale:** a synonym survives if at least one of its axioms has neither P385 nor P386.

| | In the two branches | On the parents outside them | Total |
|---|---|---|---|
| Synonyms with P385 or P386 on every axiom | 1,483 | | |
| Synonyms missing from the component | 1,483 | 63 | 1,546 |
| Definitions with P381 | 17 | | |
| Definitions missing from the component | 17 | 1 | 18 |

The synonym sync reads the component, so it never sees these synonyms.

**Fix:** drop P385, P386 and P381 as the other three are dropped:

```
--drop-axiom-annotations NCIT:P385 \
--drop-axiom-annotations NCIT:P386 \
--drop-axiom-annotations NCIT:P381 \
```

## 2. Memberships of `ncit#oncotree_slim` are removed

NCIT says of 656 classes that they are in the subset `ncit#oncotree_slim`. The component
has none of those statements. 613 of the classes are in the component.

**Cause:** the same filter. NCIT's other subsets are classes (`NCIT:C183067`), which a
property filter leaves alone. This one is declared as OBO subsets usually are:

```
<owl:AnnotationProperty rdf:about="http://purl.obolibrary.org/obo/ncit#oncotree_slim">
    <rdfs:subPropertyOf rdf:resource="http://www.geneontology.org/formats/oboInOwl#SubsetProperty"/>
</owl:AnnotationProperty>
```

It isn't in `config/properties.txt`, so every `inSubset` statement naming it mentions a
removed property and goes too.

Whether Mondo wants this subset is a separate question. Nothing in mondo-ingest reads
NCIT's subsets today.

## 3. Removed classes keep their labels, synonyms, definitions and subsets

The component declares 17,453 NCIT classes. It has annotations on about 210,000:

| On NCIT subjects | In the component | Of which on its own classes |
|---|---|---|
| `rdfs:label` | 210,009 | 17,453 |
| `oboInOwl:hasExactSynonym` | 617,089 | 55,568 |
| `IAO:0000115` | 164,421 | 15,802 |
| `oboInOwl:inSubset` | 421,983 | 31,939 |

**Cause:** the first `remove`, with `--trim false`. As with ORDO's genes
([ORDO's bug 1](../ordo/MONDO-INGEST-BUGS.md)): ROBOT then removes an axiom only if
everything in it is selected, and an annotation assertion also contains its annotation
property, which isn't a class. The class goes and its annotations stay.

**Effect:** the steps that read the component by prefix take each of those subjects for
an NCIT term. `reports/ncit_mapping_status.tsv` has 209,933 rows, 17,453 of them for
classes of the component.

## Related, not bugs in the output as such

- **33 classes are in the component for no reason of scope.** They are outside the two
  branches and are not parents of anything in them (`C3056` Castleman Disease, `C38640`
  Neoplastic B-Lymphocyte). `--trim false` keeps any axiom that mentions a class in
  scope, and a logical definition, theirs or a branch class's, mentions both.
- **229 parents from outside the branches are in the component without parents of their
  own**, for the same reason: the edge from a branch class to its parent is kept, and
  the parent's own edges are not. The subclass sync uses the edges to them (108 of the
  3,921 rows of `ncit.subclass.confirmed.robot.tsv`), so this repo takes them in
  deliberately. See the README.
