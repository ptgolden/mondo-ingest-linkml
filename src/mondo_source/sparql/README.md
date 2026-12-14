# Shared extraction queries

The default query for each Term slot whose OBO-in-OWL reading is standard. A source
replaces one by putting a file of the same name in its own `sparql/`, and adds its own
for slots not here (mappings, relationships).

Updates (`*.ru`) run first, the shared one and then the source's. The queries assume
two things by the time they run:

- every class Mondo takes in is marked
  `<https://w3id.org/monarch-initiative/mondo-source/in_scope> true`. That is always the
  source's own update;
- anything Mondo reads differently from OBO conventions has been rewritten into them.
  `00-property-map.ru` does it for the properties mondo-ingest renames in every source
  (`skos:prefLabel` as the label; `skos:altLabel`, `efo:alternative_term` and
  IAO:0000118 as exact synonyms; `efo:definition` as the definition). A source's own
  update does the rest (ORDO's Inactive clinical entity as deprecated).

| Query | Slot | Reads |
|---|---|---|
| `terms.rq` | label, deprecated, definition, replaced_by | `rdfs:label` (a class without one is still a term), `owl:deprecated true`, IAO:0000115, IAO:0100001 |
| `synonyms.rq` | synonyms | `oboInOwl:has{Exact,Related,Broad,Narrow}Synonym` and their `hasSynonymType`. The two synonyms Mondo generates from labels are added by `finalize.py` |
| `parents.rq` | parents | named `rdfs:subClassOf` parents that are in scope |
| `consider.rq` | consider | `oboInOwl:consider` |
| `subsets.rq` | subsets | `oboInOwl:inSubset` |
| `metadata.rq` | release metadata | the `owl:Ontology` header |
