# Rewrite what Mondo reads from ORDO into OBO-in-OWL conventions, so mondo-source's
# shared queries (terms, consider) read it. ORDO itself uses none of the OBO properties
# written here. Its synonyms (efo:alternative_term) and definitions (efo:definition) are
# rewritten by the shared 00-property-map.ru; ORDO's only citation for any definition
# is "Orphanet", which is not taken in.
#
# - Everything under Inactive clinical entity (C041), including C041 and its own
#   category classes, is deprecated (mondo-ingest's fix_deprecated.ru). ORDO's
#   free-text reason_for_inactivation is not taken in.
# - "Moved to" (C056), which ORDO defines as redirection to a code of replacement
#   -> IAO:0100001 (term replaced by).
# - "Referred to" (C057), which suggests a target without claiming replacement
#   -> oboInOwl:consider.
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>
PREFIX oio: <http://www.geneontology.org/formats/oboInOwl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

INSERT { ?id owl:deprecated "true"^^xsd:boolean }
WHERE { ?id rdfs:subClassOf* <http://www.orpha.net/ORDO/Orphanet_C041> } ;

INSERT { ?id obo:IAO_0100001 ?target }
WHERE { ?id rdfs:subClassOf [ owl:onProperty <http://www.orpha.net/ORDO/Orphanet_C056> ; owl:someValuesFrom ?target ] } ;

INSERT { ?id oio:consider ?target }
WHERE { ?id rdfs:subClassOf [ owl:onProperty <http://www.orpha.net/ORDO/Orphanet_C057> ; owl:someValuesFrom ?target ] }
