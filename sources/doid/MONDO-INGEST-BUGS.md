# Bugs found in mondo-ingest's DOID output

Found while reproducing mondo-ingest's DOID component in this repo. "mondo-ingest's
output" means the `components/doid.owl` and `mappings/doid.sssom.tsv` built for its data
release of 2026-11-17, from DOID's release of 2026-10-29; the code is
mondo-ingest@430eb0b. This repo's DOID was built from the same download.

The first two come from the property filter at the end of the recipe
(`mondo-ingest.Makefile`, `$(COMPONENTSDIR)/doid.owl`), as with
[NCIT](../ncit/MONDO-INGEST-BUGS.md):

```
remove -T config/properties.txt --select complement --select properties --trim true \
```

Every property not listed in `config/properties.txt` goes, and with `--trim true` so
does every axiom that mentions one, in its annotations too.

## 1. A definition with an evidence code is removed

DOID gives 8,431 of the component's classes a definition that the component doesn't
have. It has 1,719.

DOID annotates a definition with where it comes from, and usually with evidence codes:

```
IAO:0000115 "A vascular cancer that derives_from the cells that line the walls of blood vessels or lymphatic vessels."
    dc:type ECO:0007636
    dc:type ECO:0007638
    oboInOwl:hasDbXref "url:https://en.wikipedia.org/wiki/Angiosarcoma"
```

**Cause:** `dc:type` isn't in `config/properties.txt`. The filter removes the whole
axiom, definition included. `rm_xref_by_prefix.ru` has already removed the `url:`
xrefs, but nothing strips `dc:type`.

**Scale:** exactly the definitions with an evidence code. Of the component's 12,420
classes, 8,431 have one, and none of those 8,431 has a definition in the component.

**Fix:** add `--drop-axiom-annotations dc:type` to the `remove` before the filter, or
`dc:type` to `config/properties.txt`.

## 2. Every subset membership is removed

DOID puts 8,023 of its classes in one or more of 19 subsets (`DO_rare_slim`,
`DO_cancer_slim`, `NCIthesaurus`): 11,105 memberships. The component has none.

**Cause:** the same filter. DOID declares each subset as an annotation property
(`doid#DO_rare_slim`, a subproperty of `oboInOwl:SubsetProperty`), and none is in
`config/properties.txt`, so every `inSubset` statement mentions a removed property.

mondo-ingest does use one of them: `doid-rare.robot.tsv` is built from `DO_rare_slim`,
read from the mirror.

## 3. DOID's SKOS mappings to OMIM are dropped from `doid.sssom.tsv`

DOID states 548 SKOS mappings to OMIM (`skos:exactMatch "MIM:101000"`). `fix_mim.ru`
rewrites `MIM:` as `OMIM:` in xrefs only, so in the component these keep DOID's prefix,
which the SSSOM metadata doesn't have, and `sssom parse` leaves them out.

Most are not missed: 537 of the exact ones are also the term's only OMIM xref, which
`fix_make_omim_exact.ru` turns into the same exact match. 11 are lost: 2 exact, 4 broad,
2 narrow and 3 related. One mapping to SNOMED CT is lost the same way, its prefix
carrying a date the metadata doesn't list (`SNOMEDCT_US_2025_05_01`).

## Related, not bugs in the output as such

- **Obsolete classes keep their labels in the component**, 2,519 of them, by the
  `--trim false` of the first `remove` (see ORDO's bug 1). mondo-ingest's reports of
  mappings to deprecated terms depend on that.
- **`doid.sssom.tsv` has 394 rows whose subject isn't a DOID term**: xrefs on classes
  DOID imports from other ontologies (`CHEBI:16716`).
- **Three files give four of DOID's target prefixes different bases.**
  `metadata/doid.metadata.sssom.yml` has `ICD9CM`, `GARD`, `ICDO` and `KEGG` at
  icd.codes, bioregistry.io and kegg.jp; `metadata/mondo.sssom.config.yml` has
  placeholders for them. `ICD10CM` is icd.codes in the first and BioPortal's base in the
  second.
