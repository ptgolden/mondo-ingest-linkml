# mondo-ingest's property map (its config/property-map.sssom.tsv), which it applies to
# every source: what a source says with one of these properties is read as the OBO
# property the shared queries look for.
#
# - skos:prefLabel -> rdfs:label
# - skos:altLabel, efo:alternative_term, IAO:0000118 -> oboInOwl:hasExactSynonym. None
#   of the three has a scope; Mondo reads them as exact.
# - efo:definition -> IAO:0000115
#
# The map's other rows rename properties that nothing here reads (dc:source,
# ECO:0000218, efo:reason_for_obsolescence).
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX efo: <http://www.ebi.ac.uk/efo/>
PREFIX obo: <http://purl.obolibrary.org/obo/>
PREFIX oio: <http://www.geneontology.org/formats/oboInOwl#>

INSERT { ?id rdfs:label ?label } WHERE { ?id skos:prefLabel ?label } ;

INSERT { ?id oio:hasExactSynonym ?synonym }
WHERE {
  VALUES ?property { skos:altLabel efo:alternative_term obo:IAO_0000118 }
  ?id ?property ?synonym
} ;

INSERT { ?id obo:IAO_0000115 ?definition } WHERE { ?id efo:definition ?definition }
