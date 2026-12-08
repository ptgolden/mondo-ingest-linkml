# Mark the classes Mondo takes in from ICD-10-CM: every class in its namespace, chapters
# and blocks included, as in mondo-ingest's icd10cm-relevant-signature.sparql. BioPortal
# also puts eight properties in the namespace (ICD10CM:CODE_FIRST), which aren't classes.
PREFIX owl: <http://www.w3.org/2002/07/owl#>

INSERT { ?term <https://w3id.org/monarch-initiative/mondo-source/in_scope> true }
WHERE {
  ?term a owl:Class .
  FILTER(STRSTARTS(STR(?term), "http://purl.bioontology.org/ontology/ICD10CM/"))
}
