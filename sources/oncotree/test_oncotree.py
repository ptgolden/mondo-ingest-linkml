import json

from click.testing import CliRunner

from extract import TumorType, Version, curie, current, main, mapping, mappings, metadata, retired


def tumor_type(code="KNEE", parent="TISSUE", references=None, history=(), precursors=(), revocations=()) -> TumorType:
    return TumorType.model_validate(
        {
            "code": code,
            "name": f"{code.capitalize()} Tumor",
            "parent": parent,
            "externalReferences": references or {},
            "history": list(history),
            "precursors": list(precursors),
            "revocations": list(revocations),
        }
    )


def version(identifier: str, date: str) -> Version:
    return Version(api_identifier=identifier, release_date=date)


def test_a_code_is_a_curie_under_oncotree():
    assert curie("KNEE") == "ONCOTREE:KNEE"


def test_a_reference_is_an_xref_with_the_space_around_its_identifier_dropped():
    xref = mapping("NCI", " C9900001 ")

    assert xref.predicate_id == "oboInOwl:hasDbXref"
    assert xref.object_id == "NCIT:C9900001"
    assert xref.mapping_justification == "semapv:UnspecifiedMatching"


def test_a_tumor_type_has_a_mapping_for_each_of_its_references():
    referenced = tumor_type(references={"NCI": ["C9900001"], "UMLS": ["C9900002", "C9900003"]})

    assert [m.object_id for m in mappings(referenced)] == ["NCIT:C9900001", "UMLS:C9900002", "UMLS:C9900003"]


def test_a_tumor_type_is_a_term_under_its_parent():
    term = current(tumor_type("WKNEE", parent="KNEE"), {"KNEE", "WKNEE"})

    assert term.id == "ONCOTREE:WKNEE"
    assert term.label == "Wknee Tumor"
    assert term.parents == ["ONCOTREE:KNEE"]
    assert term.mappings is None


def test_a_tumor_type_under_the_root_has_no_parent():
    assert current(tumor_type("KNEE", parent="TISSUE"), {"KNEE"}).parents is None


def test_a_retired_code_points_to_what_took_over_from_it():
    tumor_types = [
        tumor_type("KNEE", history=["OLDKNEE"], precursors=["SPLIT"], revocations=["WRONG"]),
        tumor_type("ELBOW", precursors=["SPLIT", "KNEE"]),
    ]

    terms = {term.id: term for term in retired(tumor_types, {"KNEE", "ELBOW"})}

    assert set(terms) == {"ONCOTREE:OLDKNEE", "ONCOTREE:SPLIT", "ONCOTREE:WRONG"}
    assert all(term.deprecated and term.label is None for term in terms.values())
    assert terms["ONCOTREE:OLDKNEE"].replaced_by == "ONCOTREE:KNEE"
    assert terms["ONCOTREE:SPLIT"].consider == ["ONCOTREE:KNEE", "ONCOTREE:ELBOW"]
    assert terms["ONCOTREE:WRONG"].replaced_by is None and terms["ONCOTREE:WRONG"].consider is None


def test_the_version_is_the_dated_one_released_the_same_day():
    versions = [
        version("oncotree_latest_stable", "2026-01-01"),
        version("oncotree_2025_06_01", "2025-06-01"),
        version("oncotree_2026_01_01", "2026-01-01"),
    ]

    assert metadata(versions, "oncotree_latest_stable") == {
        "source_version": "oncotree_2026_01_01",
        "source_date": "2026-01-01",
    }
    assert metadata(versions, "oncotree_2025_06_01")["source_version"] == "oncotree_2025_06_01"


def test_the_command_writes_the_extract(tmp_path):
    tumor_types = [
        {
            "code": "KNEE",
            "name": "Knee Tumor",
            "parent": "TISSUE",
            "externalReferences": {"NCI": ["C9900001"]},
            "history": [],
            "precursors": ["OLDKNEE"],
            "revocations": [],
            "level": 1,
        }
    ]
    versions = [{"api_identifier": "oncotree_2026_01_01", "release_date": "2026-01-01", "visible": True}]
    (tmp_path / "tumorTypes.json").write_text(json.dumps(tumor_types))
    (tmp_path / "versions.json").write_text(json.dumps(versions))
    arguments = [
        str(tmp_path / "tumorTypes.json"),
        str(tmp_path / "versions.json"),
        "--version",
        "oncotree_2026_01_01",
        "--output",
        str(tmp_path / "extract.json"),
    ]

    result = CliRunner().invoke(main, arguments)

    assert result.exit_code == 0, result.output
    extract = json.loads((tmp_path / "extract.json").read_text())
    assert extract["metadata"] == {"source_version": "oncotree_2026_01_01", "source_date": "2026-01-01"}
    assert [term["id"] for term in extract["terms"]] == ["ONCOTREE:KNEE", "ONCOTREE:OLDKNEE"]
    assert extract["terms"][0]["label"] == "Knee Tumor"
    assert extract["terms"][1] == {"id": "ONCOTREE:OLDKNEE", "deprecated": True, "replaced_by": "ONCOTREE:KNEE"}
