# The Human Disease Ontology for Mondo. See mondo-source's source.mk for the targets.

SOURCE := doid
SOURCE_URL := http://purl.obolibrary.org/obo/doid.owl
SOURCE_FILE := tmp/doid.owl
SSSOM_METADATA := doid.metadata.sssom.yml
# mondo-ingest runs fix-labels-with-brackets.ru on DOID.
STRIP_BRACKETS := true

MONDO_SOURCE := $(shell uv run mondo-source data-dir)
include $(MONDO_SOURCE)/source.mk
