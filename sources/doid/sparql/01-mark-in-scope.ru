# Mark the classes Mondo takes in from DOID: every class in its namespace.
#
# mondo-ingest's doid-relevant-signature.sparql takes what is under disease (DOID:4).
# The only DOID classes that aren't are the obsolete ones, which have no parent. They
# are taken in here as deprecated terms: mondo-ingest's reports of mappings to
# deprecated terms read them, through annotations its component keeps on classes it
# has removed.
PREFIX owl: <http://www.w3.org/2002/07/owl#>

INSERT { ?term <https://w3id.org/monarch-initiative/mondo-source/in_scope> true }
WHERE {
  ?term a owl:Class .
  FILTER(STRSTARTS(STR(?term), "http://purl.obolibrary.org/obo/DOID_"))
}
