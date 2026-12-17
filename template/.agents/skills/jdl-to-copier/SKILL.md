---
name: jdl-to-copier
description: >-
  Use when an entity model written for JHipster (a .jdl file, JDL pasted in chat, or .jhipster/*.json entity files) has to become entities of a project generated from the app_base_copier Django + DRF template, when someone asks to "migrate", "convert" or "port" JDL or JHipster entities to Copier, to the entity YAML or to Django, or when an entity YAML answers file (.copier-answers.entity-*.yml) fails validation. Covers JHipster 9.4.0 (Java 21, Spring Boot 4.1.1) as source and Copier 9.19.1, Python 3.14, Django 6.1 and DRF 3.18 as target, including Banner tables, @BannerRef, relationships, pagination, filters and the built-in User entity.
---

# JDL to Copier entity YAML

Each entity of a generated project is one YAML file, validated by `references/entity-yaml.schema.json`, passed to `copier copy --data-file`, and kept by Copier as `.copier-answers.entity-<kebab>.yml`. This skill turns JHipster's entity model into those files plus the exact commands to apply them.

**Core rules**
1. JHipster's own parser reads the JDL; this skill never parses JDL by hand when a JHipster 9.4 binary is available.
2. The JSON Schema is the contract. A key that is not in it does not exist: no invented keys.
3. Anything that would change the data model and has no mapping goes to **Needs a decision**, with no YAML for that entity. It is never dropped silently.

## Workflow

1. **Get the JHipster JSON.**
   - Input is `.jhipster/*.json`: use it as is.
   - Input is JDL: in a scratch directory (never inside a JHipster project's working tree), copy a `.yo-rc.json` and the `.jdl`, then run `<jhipster-project>/node_modules/.bin/jhipster jdl model.jdl --json-only --skip-install --force --no-insight`. Details: `references/jdl-jhipster-9.4.md`.
   - No Node available: convert by hand following `references/type-mapping.md` and the schema, and add "converted by hand, not by the JHipster parser" to the report.
2. **Convert** (with `jsonschema`, so the output is checked against the contract):
   `uv run --no-project --with jsonschema python3 <skill>/scripts/jhipster_json_to_yaml.py --input <dir with json> --output <out dir> --template <ABSOLUTE path or URL of the app_base_copier repository root> --project <project dir>`
   Without `uv`: `pip install jsonschema` first. If the report says `Schema validation: SKIPPED`, the YAML is not checked yet: fix that before step 4.
   The script maps types and validations, applies this template's annotations, orders entities so relationship targets come first, validates against the schema (when `jsonschema` is installed) and writes `REPORT.md`. Exit code `2` means at least one blocker.
3. **Resolve blockers with the model's owner.** Do not pick an option for them. Typical: relationship to built-in `User`, relationship to a Banner entity, `@PrimaryKey` outside `@Banner`, `embedded`, cycles.
4. **Dry run each YAML** in order: `copier copy --pretend --trust --data-file <yml> <template> <project>`.
5. **Hand over the report** (shape below). Generating the entities is a separate step the person runs or asks for.

## Report shape

The answer to the person is `REPORT.md`, in their language, with these four sections in this order:

1. **Files**: absolute path of each YAML written.
2. **Order and commands**: one `copier copy --trust --data-file <abs yml> --answers-file .copier-answers.entity-<kebab>.yml <ABS template> <project>` per entity, targets before sources.
3. **Ignored (with reason)**: every JDL option or annotation that had no effect (`dto`, `service`, `search`, `microservice`...).
4. **Needs a decision**: every blocker, with the concrete options.

## Annotations this template adds to JDL

JHipster keeps unknown annotations in the JSON (`annotations` for entities, `options` for fields), so they survive its parser:

| JDL | YAML |
| --- | --- |
| `@Banner` + `entity Name(TABLE)` | `banner: true`, `table`, `read_only: true` |
| `@Authorities("ROLE_A,ROLE_B")` | `authorities` (mandatory with `@Banner`) |
| `@PrimaryKey("fieldA,fieldB")` | `primary_key`: field names, only with `@Banner` |
| `@Column("ORACLE_COL")` | `column` (mandatory on every field of a `@Banner` entity) |
| `@BannerRef` on an Integer/Long field | `type: BannerRef` (PIDM, no FK) |

## Quick reference

| JDL | YAML |
| --- | --- |
| `nombre String required maxlength(100)` | `{name: nombre, type: String, validations: {required: true, maxlength: 100}}` |
| `estado EstadoEstudiante` + `enum EstadoEstudiante {A, B}` | `{name: estado, type: Enum, enum_name: EstadoEstudiante, values: [A, B]}` |
| `relationship ManyToOne { A{b(nombre) required} to B }` | on A: `{kind: many-to-one, name: b, target: B, display_field: nombre, required: true}` |
| `pagination A with pagination` / none | `pagination: pagination` / `pagination: "no"` (quoted: bare `no` is a YAML boolean) |
| `filter A` | `filtering: true` |
| `readOnly A` | `read_only: true` |

## Common mistakes

| Mistake | Correct |
| --- | --- |
| Inventing keys (`columns`, `enumName`, `label`) | Only schema keys; check with the schema |
| `primary_key: [GORIROL_PIDM, ...]` | Field names: `primary_key: [pidm, roleGroup, role]`; columns go in each field's `column` |
| Dropping `to User with builtInEntity` and moving on | Blocker: no user table exists; ask whether to drop it or store the login (`sub`) in a String field |
| `ForeignKey` to a Banner table | `@BannerRef` field |
| Relative template path in the commands | Absolute path or URL: a relative `_src_path` breaks `copier update` |
| `pagination: no` unquoted | `pagination: "no"` |
| Running `jhipster jdl` inside the JHipster project | Scratch directory: it overwrites that project's `.jhipster/` |
| Generating a source before its relationship target | Follow the report order |

## References

- `references/entity-yaml.schema.json`: the contract (JSON Schema 2020-12).
- `references/jdl-jhipster-9.4.md`: source side: getting the JSON, grammar subset, real 9.4.0 JSON, template annotations, what JHipster generated in Java.
- `references/type-mapping.md`: JDL -> Django/Oracle -> DRF -> TypeScript, validations, relationships, no-equivalent table.
- `references/copier-9.19.md`: target side: copy, per-entity update, absolute template path, dry run.
- Tests: `uv run --no-project --with pytest --with jsonschema --with pyyaml pytest <skill>/tests -q`.
