#!/usr/bin/env python3
"""Convert JHipster 9.4 entity JSON (.jhipster/*.json) into Copier entity answer files.

Stdlib only. Usage:

    python3 jhipster_json_to_yaml.py --input <dir with *.json> --output <dir>
        [--template <ABSOLUTE path or URL of the app_base_copier repository root>]
        [--project <project dir>]

Writes one <kebab>.yml per convertible entity and REPORT.md, prints the report.
Exit codes: 0 = all converted; 2 = at least one blocker that needs a human
decision (blocked entities get no YAML); 1 = usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
SCALAR_TYPES = {
    "String", "Integer", "Long", "BigDecimal", "Float", "Double", "Boolean",
    "LocalDate", "ZonedDateTime", "Instant", "Duration", "UUID",
    "Blob", "AnyBlob", "ImageBlob", "TextBlob",
}
BLOB_CONTENT = {"image": "ImageBlob", "any": "AnyBlob", "text": "TextBlob"}
INT_RULES = ("minlength", "maxlength", "minbytes", "maxbytes")
NUM_RULES = ("min", "max")
# Entity-level JSON keys and what happens to them.
IGNORED_IMPLICIT = {
    "dto": "DTOs are implicit (DRF serializer)",
    "service": "the service layer is always generated",
}
IGNORED_NOT_APPLICABLE = {
    "searchEngine": "no Elasticsearch in the template",
    "microserviceName": "the template only generates monoliths",
    "clientRootFolder": "entities always live in frontend/app/entities/<kebab>",
    "angularJSSuffix": "no Angular",
    "skipClient": "the subtemplate always generates API and UI (profile backend skips the UI)",
    "skipServer": "the subtemplate always generates API and UI",
    "microfrontend": "the template only generates monoliths",
    "changelogDate": "no Liquibase; Django migrations are generated",
    "fluentMethods": "not applicable to Python",
}
BLOCKING_ENTITY_KEYS = {
    "embedded": "embedded entities have no equivalent; model them as a regular entity or as fields",
}
KNOWN_ENTITY_KEYS = {
    "name", "fields", "relationships", "annotations", "applications", "documentation",
    "entityTableName", "pagination", "jpaMetamodelFiltering", "readOnly",
} | set(IGNORED_IMPLICIT) | set(IGNORED_NOT_APPLICABLE) | set(BLOCKING_ENTITY_KEYS)
BUILT_IN = {"user", "authority"}


def kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


def upper_snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).upper()


def pascal(name: str) -> str:
    return name[:1].upper() + name[1:]


@dataclass
class EntityResult:
    name: str
    data: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    depends_on: set[str] = field(default_factory=set)


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    return [str(v) for v in value]


def convert_field(raw: dict[str, Any], res: EntityResult, banner: bool) -> dict[str, Any] | None:
    name = raw["fieldName"]
    jtype = raw["fieldType"]
    options = raw.get("options") or {}
    out: dict[str, Any] = {"name": name}

    if raw.get("fieldValues") is not None:
        out["type"] = "Enum"
        out["enum_name"] = jtype
        out["values"] = _as_list(raw["fieldValues"])
    elif jtype in ("byte[]", "Blob") and raw.get("fieldTypeBlobContent") in BLOB_CONTENT:
        out["type"] = BLOB_CONTENT[raw["fieldTypeBlobContent"]]
    elif jtype in SCALAR_TYPES:
        out["type"] = jtype
    else:
        res.blockers.append(f"field `{name}`: type `{jtype}` has no mapping")
        return None

    if options.get("bannerRef"):
        if out["type"] not in ("Integer", "Long"):
            res.blockers.append(f"field `{name}`: @BannerRef needs an Integer or Long PIDM field, got `{out['type']}`")
            return None
        out["type"] = "BannerRef"
    if "column" in options:
        out["column"] = str(options["column"]).upper()
    elif banner:
        res.blockers.append(f"field `{name}`: Banner entities need @Column(\"<ORACLE_COLUMN>\") on every field")
    for key in sorted(set(options) - {"bannerRef", "column"}):
        res.warnings.append(f"field `{name}`: annotation `@{key}` ignored (not part of the entity YAML)")

    if raw.get("documentation"):
        out["documentation"] = raw["documentation"]

    validations: dict[str, Any] = {}
    for rule in _as_list(raw.get("fieldValidateRules")):
        if rule in ("required", "unique"):
            validations[rule] = True
            continue
        suffix = rule[:1].upper() + rule[1:]
        value = raw.get(f"fieldValidateRules{suffix}")
        if value is None:
            res.blockers.append(f"field `{name}`: rule `{rule}` without value")
        elif rule in INT_RULES:
            validations[rule] = int(value)
        elif rule in NUM_RULES:
            number = float(value)
            validations[rule] = int(number) if number.is_integer() else number
        elif rule == "pattern":
            validations[rule] = str(value)
        else:
            res.warnings.append(f"field `{name}`: validation `{rule}` ignored (unknown)")
    if validations:
        out["validations"] = validations
    return out


def convert_relationship(raw: dict[str, Any], res: EntityResult, banner_entities: set[str]) -> dict[str, Any] | None:
    name = raw["relationshipName"]
    other = raw["otherEntityName"]
    if raw.get("relationshipWithBuiltInEntity") or other.lower() in BUILT_IN:
        res.blockers.append(
            f"relationship `{name}` targets built-in `{other}`: the template has no user table "
            "(skipUserManagement). Decide: drop it, or replace it with a String field holding the "
            "user login (`sub`), e.g. `" + name + "Login`."
        )
        return None
    target = pascal(other)
    if target in banner_entities:
        res.blockers.append(
            f"relationship `{name}` targets Banner entity `{target}`: no foreign keys to Banner. "
            f"Use a field annotated @BannerRef (PIDM) instead."
        )
        return None
    kind = raw["relationshipType"]
    owner = raw.get("relationshipSide", "left") == "left"
    out: dict[str, Any] = {"kind": kind, "name": name, "target": target}
    if raw.get("otherEntityField") and raw["otherEntityField"] != "id":
        out["display_field"] = raw["otherEntityField"]
    if "required" in _as_list(raw.get("relationshipValidateRules")):
        out["required"] = True
    if not owner:
        out["owner"] = False
    if raw.get("otherEntityRelationshipName"):
        out["inverse_name"] = raw["otherEntityRelationshipName"]
    if kind != "one-to-many" and owner and target != res.name:
        res.depends_on.add(target)
    return out


def convert_entity(raw: dict[str, Any], banner_entities: set[str]) -> EntityResult:
    res = EntityResult(name=raw["name"])
    ann = raw.get("annotations") or {}
    banner = bool(ann.get("banner"))
    data: dict[str, Any] = {"schema_version": SCHEMA_VERSION, "entity": res.name}
    if raw.get("documentation"):
        data["documentation"] = raw["documentation"]
    if raw.get("entityTableName"):
        data["table"] = str(raw["entityTableName"]).upper()
    elif banner:
        res.blockers.append("Banner entity without table: declare it as `entity Name(TABLE)`")
    if banner:
        data["banner"] = True
        data["read_only"] = True
    elif raw.get("readOnly"):
        data["read_only"] = True
    data["pagination"] = raw.get("pagination") or "no"
    if raw.get("jpaMetamodelFiltering"):
        data["filtering"] = True
    authorities = _as_list(ann.get("authorities"))
    if authorities:
        data["authorities"] = authorities
    elif banner:
        res.blockers.append('Banner entity without @Authorities("ROLE_X"): Banner data is personal, a role is mandatory')
    primary_key = _as_list(ann.get("primaryKey"))
    if primary_key:
        if banner:
            data["primary_key"] = primary_key
        else:
            res.blockers.append(
                "@PrimaryKey outside a Banner entity: new entities use a generated id; "
                "declare composite uniqueness with `unique` on the fields instead"
            )
    for key in sorted(set(ann) - {"banner", "authorities", "primaryKey"}):
        res.warnings.append(f"annotation `@{key}` ignored (not part of the entity YAML)")

    for key in sorted(raw):
        if key in IGNORED_IMPLICIT and raw[key] not in (None, "no", False):
            res.warnings.append(f"`{key}: {raw[key]}` ignored: {IGNORED_IMPLICIT[key]}")
        elif key in IGNORED_NOT_APPLICABLE and raw[key] not in (None, False, ""):
            res.warnings.append(f"`{key}` ignored: {IGNORED_NOT_APPLICABLE[key]}")
        elif key in BLOCKING_ENTITY_KEYS and raw[key]:
            res.blockers.append(f"`{key}`: {BLOCKING_ENTITY_KEYS[key]}")
        elif key not in KNOWN_ENTITY_KEYS:
            res.warnings.append(f"`{key}` ignored (unknown JHipster option)")

    fields = [f for f in (convert_field(x, res, banner) for x in raw.get("fields") or []) if f]
    if not fields and not res.blockers:
        res.blockers.append("entity without fields")
    data["fields"] = fields
    if banner:
        names = {f["name"] for f in fields}
        missing = [k for k in primary_key if k not in names]
        if missing:
            res.blockers.append(f"@PrimaryKey names unknown fields: {missing} (use field names, not column names)")
        if raw.get("relationships"):
            res.blockers.append("Banner entities cannot declare relationships")
    rels = [r for r in (convert_relationship(x, res, banner_entities) for x in raw.get("relationships") or []) if r]
    if rels and not banner:
        data["relationships"] = rels
    res.data = data
    return res


def order_entities(results: dict[str, EntityResult], existing: set[str]) -> list[str]:
    """Targets before sources. Cycles and unknown targets become blockers."""
    for res in results.values():
        for dep in sorted(res.depends_on):
            if dep not in results and dep not in existing:
                res.blockers.append(f"relationship target `{dep}` is neither in this JDL nor already generated in the project")
    ordered: list[str] = []
    state: dict[str, int] = {}

    def visit(name: str, stack: list[str]) -> None:
        if state.get(name) == 2:
            return
        if state.get(name) == 1:
            cycle = " -> ".join([*stack[stack.index(name):], name])
            for member in stack[stack.index(name):]:
                results[member].blockers.append(f"relationship cycle {cycle}: make one side optional and non-owner")
            return
        state[name] = 1
        for dep in sorted(results[name].depends_on):
            if dep in results:
                visit(dep, [*stack, name])
        state[name] = 2
        ordered.append(name)

    for name in sorted(results):
        visit(name, [])
    return ordered


def to_yaml(value: Any, indent: int = 0) -> str:
    """Minimal YAML emitter. Strings use JSON quoting, which is valid YAML."""
    pad = " " * indent
    if isinstance(value, dict):
        lines = []
        for key, item in value.items():
            if isinstance(item, (dict, list)) and item:
                lines.append(f"{pad}{key}:\n{to_yaml(item, indent + 2)}")
            else:
                lines.append(f"{pad}{key}: {_scalar(item)}")
        return "\n".join(lines)
    if isinstance(value, list):
        lines = []
        for item in value:
            if isinstance(item, dict) and item:
                body = to_yaml(item, indent + 2)
                lines.append(f"{pad}- {body.lstrip()}")
            else:
                lines.append(f"{pad}- {_scalar(item)}")
        return "\n".join(lines)
    return f"{pad}{_scalar(value)}"


def _scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, (dict, list)):
        return "{}" if isinstance(value, dict) else "[]"
    return json.dumps(str(value), ensure_ascii=False)


def schema_validation_available() -> bool:
    try:
        import jsonschema  # type: ignore[import-not-found]  # noqa: F401
    except ImportError:
        return False
    return True


def validate_with_schema(data: dict[str, Any], schema_path: Path) -> list[str]:
    if not schema_validation_available():
        return []
    import jsonschema  # type: ignore[import-not-found]

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    return [f"schema: {'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in validator.iter_errors(data)]


def build_report(results: dict[str, EntityResult], order: list[str], outdir: Path, template: str, project: str) -> str:
    ok = [n for n in order if not results[n].blockers]
    blocked = [n for n in order if results[n].blockers]
    lines = ["# jdl-to-copier report", ""]
    if schema_validation_available():
        lines += ["Schema validation: done (references/entity-yaml.schema.json).", ""]
    else:
        lines += [
            "Schema validation: **SKIPPED** (`jsonschema` not installed). Re-run with "
            "`uv run --no-project --with jsonschema python3 <skill>/scripts/jhipster_json_to_yaml.py ...` "
            "before generating.",
            "",
        ]
    lines.append("## Files")
    lines += [f"- `{(outdir / (kebab(n) + '.yml')).resolve()}`" for n in ok] or ["- (none)"]
    lines += ["", "## Order and commands", "", "Run from any directory, in this order. Copier needs the template as an ABSOLUTE path or URL, or `copier update` breaks later.", "", "```bash"]
    for n in ok:
        data_file = (outdir / (kebab(n) + ".yml")).resolve()
        lines.append(
            f"copier copy --trust --data-file {data_file} "
            f"--answers-file .copier-answers.entity-{kebab(n)}.yml {template} {project}"
        )
    lines += ["```", "", "## Ignored (with reason)"]
    ignored = [f"- {n}: {w}" for n in order for w in results[n].warnings]
    lines += ignored or ["- (nothing)"]
    lines += ["", "## Needs a decision"]
    if blocked:
        lines.append("No YAML was written for these entities. Ask the person who owns the model; do not guess.")
        lines += [f"- **{n}**: {b}" for n in blocked for b in results[n].blockers]
    else:
        lines.append("- (nothing)")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", required=True, type=Path, help="directory with JHipster entity JSON files")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--template", default="<ABSOLUTE_APP_BASE_COPIER>", help="absolute path or URL of the app_base_copier repository root")
    parser.add_argument("--project", default="<PROJECT_DIR>", help="target project; used to find already generated entities")
    args = parser.parse_args(argv)

    if not args.template.startswith("<") and not (Path(args.template).is_absolute() or "://" in args.template or args.template.startswith(("gh:", "gl:", "git@"))):
        print("error: --template must be an absolute path or a URL", file=sys.stderr)
        return 1
    files = sorted(args.input.glob("*.json"))
    if not files:
        print(f"error: no *.json in {args.input}", file=sys.stderr)
        return 1

    raws = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    banner_entities = {r["name"] for r in raws if (r.get("annotations") or {}).get("banner")}
    existing: set[str] = set()
    if not args.project.startswith("<"):
        for answers in Path(args.project).glob(".copier-answers.entity-*.yml"):
            match = re.search(r"^entity:\s*\"?([A-Za-z0-9]+)", answers.read_text(encoding="utf-8"), re.M)
            if match:
                existing.add(match.group(1))

    results = {r["name"]: convert_entity(r, banner_entities) for r in raws}
    order = order_entities(results, existing)
    schema_path = Path(__file__).resolve().parent.parent / "references" / "entity-yaml.schema.json"
    args.output.mkdir(parents=True, exist_ok=True)
    for name in order:
        res = results[name]
        if not res.blockers:
            res.blockers += validate_with_schema(res.data, schema_path)
        if not res.blockers:
            (args.output / f"{kebab(name)}.yml").write_text(to_yaml(res.data) + "\n", encoding="utf-8")

    report = build_report(results, order, args.output, args.template, args.project)
    (args.output / "REPORT.md").write_text(report, encoding="utf-8")
    print(report)
    return 2 if any(r.blockers for r in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
