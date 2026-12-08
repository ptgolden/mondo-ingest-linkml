# NCI Thesaurus (OBO Edition) for Mondo. See mondo-source's source.mk for the targets.

SOURCE := ncit
# The OBO Edition, the same file mondo-ingest mirrors. 812 MB.
SOURCE_URL := http://purl.obolibrary.org/obo/ncit.owl
SOURCE_FILE := tmp/ncit.owl
SSSOM_METADATA := ncit.metadata.sssom.yml
# No STRIP_BRACKETS: mondo-ingest doesn't run fix-labels-with-brackets.ru on NCIT, whose
# final brackets are mostly cytogenetics ("... with t(5;12)(q31;p12)").

MONDO_SOURCE := $(shell uv run mondo-source data-dir)
include $(MONDO_SOURCE)/source.mk
