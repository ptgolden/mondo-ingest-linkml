# Mark the classes Mondo takes in from NCIT.
#
# In scope: Neoplasm (C3262) and Non-Human or Experimental Organism Neoplasm by Organism
# (C134533) with everything under them, as in mondo-ingest's
# ncit-relevant-signature.sparql; and the parents those classes have outside the two
# branches (C107377 Musculoskeletal Disorder, for one). mondo-ingest's component keeps
# those as referenced classes, and its subclass sync reads the edges to them.
prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>
prefix obo: <http://purl.obolibrary.org/obo/>

INSERT { ?term <https://w3id.org/monarch-initiative/mondo-source/in_scope> true }
WHERE {
  VALUES ?root { obo:NCIT_C3262 obo:NCIT_C134533 }
  { ?term rdfs:subClassOf* ?root }
  UNION
  { ?under rdfs:subClassOf* ?root ; rdfs:subClassOf ?term }
  FILTER(isIRI(?term))
}
