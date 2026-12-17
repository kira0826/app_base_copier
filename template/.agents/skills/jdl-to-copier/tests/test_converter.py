"""Tests for scripts/jhipster_json_to_yaml.py.

Fixtures in fixtures/jhipster-9.4/ were produced by JHipster 9.4.0 from fixtures/model.jdl:
    jhipster jdl model.jdl --json-only --skip-install --force --no-insight
Run: uv run --with pytest --with jsonschema --with pyyaml pytest <skill>/tests -q
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest
import yaml

SKILL = Path(__file__).resolve().parent.parent
FIXTURES = SKILL / "tests" / "fixtures" / "jhipster-9.4"
SCHEMA = json.loads((SKILL / "references" / "entity-yaml.schema.json").read_text(encoding="utf-8"))

spec = importlib.util.spec_from_file_location("conv", SKILL / "scripts" / "jhipster_json_to_yaml.py")
assert spec and spec.loader
conv = importlib.util.module_from_spec(spec)
sys.modules["conv"] = conv
spec.loader.exec_module(conv)


def run(tmp_path: Path, *extra: str, src: Path = FIXTURES) -> tuple[int, Path]:
    out = tmp_path / "out"
    code = conv.main(["--input", str(src), "--output", str(out), *extra])
    return code, out


def load(out: Path, name: str) -> dict:
    return yaml.safe_load((out / f"{name}.yml").read_text(encoding="utf-8"))


def test_outputs_are_valid_against_schema(tmp_path: Path) -> None:
    jsonschema = pytest.importorskip("jsonschema")
    _, out = run(tmp_path)
    for path in out.glob("*.yml"):
        jsonschema.validate(yaml.safe_load(path.read_text(encoding="utf-8")), SCHEMA)


def test_estudiante_mapping(tmp_path: Path) -> None:
    _, out = run(tmp_path)
    data = load(out, "estudiante")
    assert data["pagination"] == "pagination"
    assert data["filtering"] is True
    estado = next(f for f in data["fields"] if f["name"] == "estado")
    assert estado == {"name": "estado", "type": "Enum", "enum_name": "EstadoEstudiante", "values": ["ACTIVO", "INACTIVO", "GRADUADO"]}
    assert data["relationships"] == [
        {"kind": "many-to-one", "name": "programa", "target": "Programa", "display_field": "nombre", "required": True}
    ]
    promedio = next(f for f in data["fields"] if f["name"] == "promedio")
    assert promedio["validations"] == {"min": 0, "max": 5.5}


def test_banner_entity_mapping(tmp_path: Path) -> None:
    _, out = run(tmp_path)
    data = load(out, "audiencia")
    assert data["table"] == "GORIROL"
    assert data["banner"] is True and data["read_only"] is True
    assert data["authorities"] == ["ROLE_ADMIN"]
    assert data["primary_key"] == ["pidm", "roleGroup", "role"]
    assert [f["column"] for f in data["fields"]] == ["GORIROL_PIDM", "GORIROL_ROLE_GROUP", "GORIROL_ROLE"]


def test_pagination_no_is_a_string(tmp_path: Path) -> None:
    _, out = run(tmp_path)
    assert load(out, "programa")["pagination"] == "no"


def test_builtin_user_blocks_entity_and_exits_2(tmp_path: Path) -> None:
    code, out = run(tmp_path)
    assert code == 2
    assert not (out / "solicitud.yml").exists()
    report = (out / "REPORT.md").read_text(encoding="utf-8")
    assert "**Solicitud**" in report and "built-in `user`" in report


def test_ignored_options_are_reported(tmp_path: Path) -> None:
    _, out = run(tmp_path)
    report = (out / "REPORT.md").read_text(encoding="utf-8")
    assert "Programa: `searchEngine` ignored" in report
    assert "Estudiante: `dto: mapstruct` ignored" in report


def test_targets_come_before_sources(tmp_path: Path) -> None:
    _, out = run(tmp_path, "--template", "/abs/entity")
    report = (out / "REPORT.md").read_text(encoding="utf-8")
    assert report.index("entity-programa.yml") < report.index("entity-estudiante.yml")


def test_relative_template_is_rejected(tmp_path: Path) -> None:
    code, _ = run(tmp_path, "--template", "entity")
    assert code == 1


def test_banner_ref_field(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    raw = json.loads((FIXTURES / "Solicitud.json").read_text(encoding="utf-8"))
    raw["relationships"] = []
    (src / "Solicitud.json").write_text(json.dumps(raw), encoding="utf-8")
    code, out = run(tmp_path, src=src)
    assert code == 0
    field = load(out, "solicitud")["fields"][0]
    assert field == {"name": "estudianteBanner", "type": "BannerRef", "validations": {"required": True}}


def test_relationship_to_banner_entity_is_blocked(tmp_path: Path) -> None:
    src = tmp_path / "src"
    shutil.copytree(FIXTURES, src)
    raw = json.loads((src / "Programa.json").read_text(encoding="utf-8"))
    raw["relationships"] = [{"relationshipName": "audiencia", "otherEntityName": "audiencia",
                             "relationshipType": "many-to-one", "relationshipSide": "left"}]
    (src / "Programa.json").write_text(json.dumps(raw), encoding="utf-8")
    code, out = run(tmp_path, src=src)
    assert code == 2
    assert "targets Banner entity `Audiencia`" in (out / "REPORT.md").read_text(encoding="utf-8")


def test_primary_key_outside_banner_is_blocked(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    raw = json.loads((FIXTURES / "Programa.json").read_text(encoding="utf-8"))
    raw["annotations"] = {"primaryKey": "codigo,nombre"}
    (src / "Programa.json").write_text(json.dumps(raw), encoding="utf-8")
    code, out = run(tmp_path, src=src)
    assert code == 2
    assert "@PrimaryKey outside a Banner entity" in (out / "REPORT.md").read_text(encoding="utf-8")


def test_report_states_schema_validation(tmp_path: Path) -> None:
    _, out = run(tmp_path)
    report = (out / "REPORT.md").read_text(encoding="utf-8")
    expected = "Schema validation: done" if conv.schema_validation_available() else "Schema validation: **SKIPPED**"
    assert expected in report
