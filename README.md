# mondo-source (experiment)

An experiment for [mondo-ingest#925](https://github.com/monarch-initiative/mondo-ingest/issues/925)
("make the alignment system LinkML-first"), with two sources: Orphanet's ORDO and
ICD-10 (WHO).

The question: what does a source repo look like if its one reviewable artifact is a LinkML
YAML of **what Mondo takes in from the source**, with everything mondo-ingest needs rendered
from that YAML, so mondo-ingest only downloads files (as mondo-ingest#906 does for
ICD10WHO)? Can it keep well-defined semantics (OWL in, transformations in SPARQL) with as
little bespoke Python as possible? And how much of it is shared between sources?

An earlier design, which published a faithful YAML of the *whole* source and applied Mondo's
policy afterwards in OWL, is preserved at tag `original-yaml-approach`; its message explains
why it was replaced.

This is not production code.

## Layout

One Python package, `mondo-source`, and one directory per source:

| Directory | What it is | Would become |
|---|---|---|
| `src/mondo_source` | The shared code and data: the schema, the prefix map, the shared SPARQL, the Python (one `mondo-source` CLI), the make rules (`source.mk`), and files copied from mondo-ingest | A released package, or part of mondo-ingest |
| `sources/ordo` | ORDO's own: its Makefile settings, SPARQL and SSSOM metadata. [README](sources/ordo/README.md) | ORDO's source repo |
| `sources/icd10who` | ICD10WHO's own: its Makefile settings and 2 SPARQL files. [README](sources/icd10who/README.md) | Part of mondo-ingest-icd10who |
| `sources/doid` | DOID's own: its Makefile settings, 2 SPARQL files and SSSOM metadata. [README](sources/doid/README.md) | Part of mondo-ingest-doid |
| `sources/icd10cm` | ICD10CM's own: its Makefile settings and 1 SPARQL file. [README](sources/icd10cm/README.md) | Part of mondo-ingest-icd10cm |
| `sources/ncit` | NCIT's own: its Makefile settings and 2 SPARQL files. [README](sources/ncit/README.md) | NCIT's source repo |
| `sources/oncotree` | OncoTree's own: its Makefile, the script that reads its JSON, and SSSOM metadata. [README](sources/oncotree/README.md) | OncoTree's source repo |

No source directory is a package: its Makefile runs the `mondo-source` CLI from the
project it sits in. The five RDF sources hold no Python: ORDO's is 6 SPARQL files,
DOID's, NCIT's and ICD10WHO's are 2 each, and ICD10CM's is 1. OncoTree isn't RDF, so its directory has one script,
`extract.py`, which runs in the same environment and imports the package's models.

## Running it

`make` needs only `uv`, `curl` and GNU Make 4.3+: no ROBOT, no Java. `make bundle` also
needs Docker, for the `obolibrary/odkfull:v1.6` image (semsql, and ROBOT's metrics).

In a source directory (`sources/ordo`, `sources/icd10who`):

```sh
make            # download the source if needed; build <source>.yaml and its renderings
make bundle     # also the mirror, its signature, and the semsql db and metrics (Docker)
make validate   # linkml-validate <source>.yaml; sssom validate <source>.sssom.tsv
make refresh    # re-download the source, then build
```

At the top of the repo, `make test` runs the tests, and `make models` regenerates the
Pydantic models after a change to the schema.

Outputs, in the source's `release/`:

| File | What it is | Role |
|---|---|---|
| `<source>.yaml` | The source's in-scope terms as Mondo reads them, each carrying its SSSOM `mappings`, per the schema | **The target**: reviewed by diffing releases |
| `<source>.metadata.yaml` | The `metadata` block: source version, schema version, generated_at, … | **Target**: the freshness contract |
| `<source>.sssom.tsv` | The terms' mappings, flattened, with mondo-ingest's header | Rendering of `<source>.yaml` |
| `<source>.owl` | `<source>.yaml` as OWL, rendered by linkml-owl | Rendering, transitional until mondo-ingest reads YAML |
| `component_signature-<source>.tsv` | As mondo-ingest builds it, rows sorted by code point | Rendering |
| `mirror-<source>.owl`, `mirror_signature-<source>.tsv` | From `make bundle`; the mirror is the source as downloaded, as RDF/XML | For mondo-ingest's existing checks |
| `<source>.db`, `<source>-metrics.json` | From `make bundle`, as mondo-ingest builds them | For mondo-ingest's existing checks |

The file names are the ones mondo-ingest's targets expect (cf. `ICD10WHO_DOWNLOADS`).

## How it works

```
source RDF --mondo-source assemble: load into Oxigraph, SPARQL updates, SELECTs--> <source>.yaml
   or: an extract --mondo-source finalize--> <source>.yaml
<source>.yaml --mondo-source sssom--> <source>.sssom.tsv
<source>.yaml --mondo-source render-owl (linkml-owl, plus header and declarations)--> <source>.owl
```

- **No ROBOT outside the ODK image.** Every source is loaded into an on-disk Oxigraph
  store (`rdfstore.py`), so memory stays bounded however big the source is: all of
  NCIT (812 MB, 10.8M triples) loads with a 2.2 GB peak and queries in about 0.5 GB.
  For a small source this costs time (ORDO's extraction: about 19 s instead of 5 s).
  - The signature reports are `mondo-source select` over the same kind of store.
  - `render-owl` writes the ontology header and annotation property declarations
    itself, on linkml-owl's py-horned-owl document. The result is the same graph
    `robot annotate` made, apart from the build date.
  - The mirror is the download, converted to RDF/XML if it isn't already. mondo-ingest
    made it with `robot merge` + `odk:normalize --add-source true`, which loads the whole
    source into the OWL API to add one ontology annotation that nothing in mondo-ingest
    reads; its readers use `owl:versionIRI`/`owl:versionInfo`, which the download has.
  - Only `robot measure` remains, inside the ODK image for `make bundle`: its
    expressivity and OWL 2 profile metrics need the OWL API.

- **Mondo's reading of a source happens in SPARQL**, run in-process by Oxigraph, from two
  directories: mondo-source's `sparql/` and the source's own `sparql/`. A source file
  replaces a shared one of the same name.
  - Updates (`*.ru`) run first, in name order. A source's updates do two things:
    - mark the classes Mondo takes in, with mondo-source's `in_scope` property;
    - rewrite anything Mondo reads differently from OBO conventions into them (ORDO's
      `part_of` as parents, its `alternative_term` as exact synonyms, …).
  - Each SELECT (`*.rq`) then fills one part of the release, by its name:
    - `terms.rq` returns one row per term with all its single-valued slots;
    - every other `<slot>.rq` fills a multivalued slot (`synonyms.rq` → `Term.synonyms`);
    - a row with columns beyond `?id ?<slot>` is a nested object.
  - The shared queries read OBO-in-OWL: `terms`, `synonyms`, `parents`, `consider`,
    `subsets` and `metadata` ([sparql/README.md](src/mondo_source/sparql/README.md)).
    Sources add their own for what has no OBO convention (ORDO's mappings and
    relationships), or replace a shared one (ICD10WHO's metadata, ORDO's subsets,
    NCIT's parents).
  - Mondo's own additions are not in the queries. `finalize.py` adds the label synonyms
    (`mondo:GENERATED_FROM_LABEL`) for every source, and the bracket-stripped ones
    (`mondo:GENERATED`) for a source whose Makefile sets `STRIP_BRACKETS`, so the YAML
    shows what Mondo added rather than the source said. The second is a choice per
    source, as in mondo-ingest, which doesn't make them for NCIT or ICD11 Foundation:
    NCIT's final brackets are mostly cytogenetics (`… with t(5;12)(q31;p12)`), and
    ICD11's `(TM2)` marks a traditional-medicine concept.
  - Queries don't order their results. `finalize.py` sorts the terms and the values of
    each multivalued slot, which is what makes the output deterministic.
  - Queries do no prefix handling. They return IRIs as IRIs, and identifiers a source only
    has as strings (ORDO's xrefs) as those strings.
- **The Python leans on libraries**, and none of it is source-specific.
  - `extract.py` runs the queries and groups their rows by term into an *extract*: the
    source's terms, and what the source says about itself. `mondo-source assemble`
    leaves it in `tmp/<source>.extract.json`, to look at. Its one check of its own: a
    term with two values for a single-valued slot fails, because keeping either would
    silently drop the other.
  - `finalize.py` turns an extract into the release:
    - identifiers go to `curies`, with `prefixes.yaml` as an extended prefix map. An
      IRI is compressed and a CURIE standardised, so ORDO's spellings (`ICD-10`, `MeSH`,
      `ICD-11`) become mondo-ingest's prefixes via `prefix_synonyms`. Which slots hold
      identifiers is read from the schema;
    - Mondo's generated synonyms are added;
    - the build's metadata is added to the source's own;
    - terms are sorted by id, and each multivalued slot's values among themselves
      (mappings by object, then predicate).
  - Both use the Pydantic models generated from the schema with `gen-pydantic`.
    Building a term as one coerces types and checks required slots, CURIE patterns and
    unknown fields. The models are committed (`datamodel.py`), so that a source's own
    code can import them; a test fails while they don't match the schema.
  - `sssom.py` flattens the mappings.
  - `render_owl.py` renders the YAML as OWL with linkml-owl, which reads `owl` annotations
    in the schema: an axiom type per slot, and OWL functional-syntax templates for
    synonyms, relationships, mappings and subsets. It adds the release's prefixes to
    linkml-owl's, and gives the templates two functions: `iri()` (for ICD-10 codes like
    `A98.5+`, which OWL functional syntax can't abbreviate) and `literal()` (text as a
    quoted string, with its quotes and backslashes escaped). A mapping's object is an
    IRI, except an xref's (`oboInOwl:hasDbXref`), which OBO has as text: the CURIE.
  - `yamlio.py` writes YAML that reads back the same under YAML 1.1 and 1.2.

  The CLIs use Typer, and `uv run pyright` is clean.
- **Fail hard, and say everything at once.** Nothing is written if:
  - a term has conflicting single-valued slots (this one stops the extraction);
  - an identifier has no prefix in the map;
  - the models reject anything;
  - a term that isn't deprecated has no label;
  - two terms have the same id, or a term's parent isn't a term of the release.

  All but the first are collected over the whole extract and printed together, a line
  each: the term, the slot, the value as the source wrote it, and the problem. For a
  source read with SPARQL, the slot is also the name of the query the value came from.

## Adding a source

A directory under `sources/` with:
- a `Makefile` setting `SOURCE`, `SOURCE_URL`, `SOURCE_FILE` (RDF/XML as `.owl`, or
  Turtle), and `STRIP_BRACKETS` if Mondo takes its bracket-stripped names, then
  including `source.mk`. If the download wants a key, `CURL_OPTIONS` sends it in a
  header, from the environment: `SOURCE_URL` is published in the release's metadata;
- `sparql/` with at least a scope update, plus whatever rewrites the source into OBO
  conventions beyond the shared property map, and whatever queries it needs beyond
  the shared ones;
- SSSOM metadata, named in `SSSOM_METADATA`, if its mapping set has a description, a
  creator or a licence of its own. Without it the set has its IRI, the release's
  version and the source's licence;
- its prefixes, added to the shared `prefixes.yaml`.

A source that isn't RDF has no `SOURCE_URL`, `SOURCE_FILE` or `sparql/`. Its Makefile
names the files it downloads in `DOWNLOADS`, so that `make refresh` can fetch them
again, and gives the rules for them and for `$(EXTRACT)`: a JSON file its own code
writes, with `metadata` (what the source says about itself) and `terms`, each in the
shape of the schema's `Term`. Identifiers may be IRIs or CURIEs in any spelling
`prefixes.yaml` knows. `mondo-source finalize` does to it what it does to an RDF
source's extract. The URLs the source is downloaded from go in `SOURCE_URLS`, for the
release's metadata, unless one has a key in it: the metadata is published.

## Findings about the approach

- **A second source cost two SPARQL files.** ICD10WHO needed a scope update and a
  metadata query; everything else it uses is shared, and its output matches both
  mondo-ingest's last component and mondo-ingest-icd10who's YAML (see its README).
  Moving ORDO onto the shared queries changed none of its 11,668 terms.
- **Timings (ORDO 4.9, source already downloaded):**
  - building `ordo.yaml` takes about 35 s (on-disk Oxigraph load, updates, queries,
    models, YAML);
  - linkml-owl renders `ordo.owl` in about a minute. Before 0.5.1 it took 290 s; 0.5.1
    has three fixes from this work (memoising slot lookups, compiling each template
    once, lazy logging arguments), with identical output. The ROBOT-template rendering
    it replaced took about 30 s;
  - for ICD10WHO, the render takes 23 s (114 s before 0.5.1);
  - `make bundle` adds well under a minute for either (35 s for ICD10WHO);
  - `make validate` takes about 1.5 minutes for ORDO, almost all YAML parsing.
- **YAML is a cost and a correctness hazard, and stays because curators read it.**
  - The faithful 25 MB YAML of the original approach took 10.8 s to parse with PyYAML's C
    loader, 58.8 s with ruamel (YAML 1.2), and 0.23 s as JSON.
  - The gene alias `2E4` is a string under YAML 1.1 (PyYAML) but the float `20000.0` under
    YAML 1.2. `yamlio.py` quotes such strings.
- **CURIE syntax needs an explicit pattern.** `uriorcurie` alone is unconstrained in JSON
  Schema and Pydantic, so the schema puts a pattern on each CURIE slot (one YAML anchor).
  It has to be on the slots: gen-pydantic ignores patterns declared on a type.
- **Mappings are SSSOM, inline on their term.**
  - `Term.mappings` is a `TermMapping`: every slot of the `sssom-schema` package's `mapping`
    class except `subject_id` and `subject_label`.
  - It doesn't subclass `mapping`, because that class requires `subject_id` through a rule
    a subclass would inherit.
  - The SSSOM schema has no PURL for its YAML, so the import is pinned to the v1.0.0 GitHub
    URL, and redirected to the installed package with a LinkML importmap.
    `linkml-validate` has no importmap option and fetches the URL.
- **A deprecated term needn't have a label.** `label` is required of every term that
  isn't deprecated, and of no other. OMIM's moved entries and OncoTree's precursor
  codes are identifiers the source has retired without a name, and there is nothing to
  take one from. Mondo keeps its own merged terms that way
  ([mondo#889](https://github.com/monarch-initiative/mondo/issues/889)). The schema
  can't say "unless deprecated", so `finalize.py` checks it; the slot's description in
  the schema says so.
- **Timestamps.** ORDO publishes `dcterms:modified` without a timezone, so `source_date` is
  kept as a verbatim string.

## Open questions

- **Steps that need all sources at once.** Nico's concern on #906 still stands: some
  mondo-ingest steps need every source together, and those can't move into a single
  source repo.
- **An audit report.** A report of what each Mondo-interpretation step did (e.g. counts of
  generated synonyms, promoted `part_of` edges) could replace a second, faithful YAML.
- **The non-RDF path.** A source that isn't RDF has a way in (`mondo-source finalize`)
  and no source here uses it yet. Of mondo-ingest's sources, OMIM, ICD10WHO and ICD11
  Foundation don't start as RDF; ICD10WHO reaches this repo as the Turtle its own repo
  makes. Not decided: what such a source publishes as its mirror, which `make bundle`
  and mondo-ingest's checks expect.
- **`mapping_set_id` and PURLs** are placeholders until the PURL scheme is decided.
