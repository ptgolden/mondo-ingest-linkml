"""What Mondo takes in from OncoTree, as an extract for `mondo-source finalize`.

OncoTree publishes one version of its tree as a list of tumor types, each with its
code, name, parent and references to NCI Thesaurus and UMLS, and a list of versions
with their release dates. It keeps no record of a retired code except on the tumor
type that took over from it:

- `history`: earlier codes of the same tumor type (it was renamed);
- `precursors`: codes of earlier tumor types this one took over from;
- `revocations`: codes that were never valid and map to nothing.
"""

from collections import defaultdict
from pathlib import Path

import click
import pydantic

from mondo_source.datamodel import Term, TermMapping
from mondo_source.finalize import Extract

# OncoTree's name for the vocabulary a reference is to, and the prefix of its CURIEs.
REFERENCE_PREFIXES = {"NCI": "NCIT", "UMLS": "UMLS"}


class TumorType(pydantic.BaseModel):
    """One of /api/tumorTypes, with the properties read here."""

    code: str
    name: str
    parent: str
    """The code of the tumor type above it, or of the tree's root, which isn't one."""

    external_references: dict[str, list[str]] = pydantic.Field(alias="externalReferences")
    history: list[str]
    precursors: list[str]
    revocations: list[str]


class Version(pydantic.BaseModel):
    """One of /api/versions."""

    api_identifier: str
    release_date: str


def curie(code: str) -> str:
    return f"ONCOTREE:{code}"


def mapping(vocabulary: str, identifier: str) -> TermMapping:
    """A reference to an identifier in NCI Thesaurus or UMLS, as a mapping. OncoTree
    doesn't say how close a reference is. Two of its UMLS identifiers end in a space
    (GCB's and MIDD's)."""
    return TermMapping(
        predicate_id="oboInOwl:hasDbXref",
        object_id=f"{REFERENCE_PREFIXES[vocabulary]}:{identifier.strip()}",
        mapping_justification="semapv:UnspecifiedMatching",
    )


def mappings(tumor_type: TumorType) -> list[TermMapping]:
    """A tumor type's references, in every vocabulary it has them to."""
    found = []
    for vocabulary, identifiers in tumor_type.external_references.items():
        found += [mapping(vocabulary, identifier) for identifier in identifiers]
    return found


def current(tumor_type: TumorType, codes: set[str]) -> Term:
    """A tumor type as a term. The tree's root isn't a tumor type, so a top-level one
    has no parent."""
    return Term(
        id=curie(tumor_type.code),
        label=tumor_type.name,
        parents=[curie(tumor_type.parent)] if tumor_type.parent in codes else None,
        mappings=mappings(tumor_type) or None,
    )


def retired(tumor_types: list[TumorType], codes: set[str]) -> list[Term]:
    """A deprecated term for each code that is no longer a tumor type: replaced by the
    one tumor type that took over from it, or with the several to consider. OncoTree
    doesn't say what a retired code was called."""
    successors: dict[str, list[str]] = defaultdict(list)
    revoked: set[str] = set()
    for tumor_type in tumor_types:
        for code in (*tumor_type.history, *tumor_type.precursors):
            successors[code].append(curie(tumor_type.code))
        revoked.update(tumor_type.revocations)
    terms = [Term(id=curie(code), deprecated=True) for code in revoked - codes - successors.keys()]
    for code, took_over in successors.items():
        if code in codes:
            continue
        if len(took_over) == 1:
            terms.append(Term(id=curie(code), deprecated=True, replaced_by=took_over[0]))
        else:
            terms.append(Term(id=curie(code), deprecated=True, consider=took_over))
    return terms


def metadata(versions: list[Version], version: str) -> dict[str, str]:
    """The version's release date, and the dated version released that day: the name
    under which "oncotree_latest_stable" stays available."""
    (requested,) = (v for v in versions if v.api_identifier == version)
    dated = [v.api_identifier for v in versions if v.release_date == requested.release_date and v != requested]
    return {"source_version": dated[0] if dated else version, "source_date": requested.release_date}


def downloaded() -> click.Path:
    return click.Path(exists=True, dir_okay=False, path_type=Path)


@click.command()
@click.argument("tumor_types", type=downloaded())
@click.argument("versions", type=downloaded())
@click.option("--version", required=True, help="The version the tumor types are of.")
@click.option("--output", required=True, type=click.Path(dir_okay=False, path_type=Path))
def main(tumor_types: Path, versions: Path, version: str, output: Path):
    """Write the extract from OncoTree's /api/tumorTypes and /api/versions, as downloaded."""
    stated = pydantic.TypeAdapter(list[TumorType]).validate_json(tumor_types.read_bytes())
    released = pydantic.TypeAdapter(list[Version]).validate_json(versions.read_bytes())

    codes = {tumor_type.code for tumor_type in stated}
    terms = [*(current(tumor_type, codes) for tumor_type in stated), *retired(stated, codes)]
    extract = Extract(
        metadata=metadata(released, version),
        terms=[term.model_dump(mode="json", exclude_none=True) for term in terms],
    )
    output.write_text(extract.model_dump_json(indent=1))


if __name__ == "__main__":
    main()
