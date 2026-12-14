# OncoTree (Memorial Sloan Kettering's classification of cancer types) for Mondo.
# It isn't RDF: extract.py writes the extract from OncoTree's JSON. See mondo-source's
# source.mk.

SOURCE := oncotree
# One version of the tree, and the list of versions, which gives its release date.
VERSION := oncotree_latest_stable
TUMOR_TYPES_URL := https://oncotree.mskcc.org/api/tumorTypes?version=$(VERSION)
VERSIONS_URL := https://oncotree.mskcc.org/api/versions
SOURCE_URLS := $(TUMOR_TYPES_URL) $(VERSIONS_URL)
DOWNLOADS := tmp/tumorTypes.json tmp/versions.json
SSSOM_METADATA := oncotree.metadata.sssom.yml

MONDO_SOURCE := $(shell uv run mondo-source data-dir)
include $(MONDO_SOURCE)/source.mk

tmp/tumorTypes.json:
	mkdir -p tmp
	curl -sSfL -o $@.part '$(TUMOR_TYPES_URL)'
	mv $@.part $@

tmp/versions.json:
	mkdir -p tmp
	curl -sSfL -o $@.part '$(VERSIONS_URL)'
	mv $@.part $@

$(EXTRACT): extract.py $(DOWNLOADS)
	uv run python extract.py $(DOWNLOADS) --version $(VERSION) --output $@
