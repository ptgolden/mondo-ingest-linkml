# ICD-10-CM for Mondo, from BioPortal. See mondo-source's source.mk for the targets.

SOURCE := icd10cm
# BioPortal's RDF of ICD-10-CM, which it converts from UMLS. It is Turtle, whatever the
# download is called. mondo-ingest pins a submission: 27 is UMLS 2024AB.
SUBMISSION := 27
SOURCE_URL := https://data.bioontology.org/ontologies/ICD10CM/submissions/$(SUBMISSION)/download
SOURCE_FILE := tmp/icd10cm.ttl
# BioPortal wants an API key. It is sent in a header, from the environment, and is not
# part of SOURCE_URL, which is published in the release's metadata.
CURL_OPTIONS = -H "Authorization: apikey token=$$BIOPORTAL_API_KEY"
# mondo-ingest runs fix-labels-with-brackets.ru on ICD10CM.
STRIP_BRACKETS := true

MONDO_SOURCE := $(shell uv run mondo-source data-dir)
include $(MONDO_SOURCE)/source.mk
