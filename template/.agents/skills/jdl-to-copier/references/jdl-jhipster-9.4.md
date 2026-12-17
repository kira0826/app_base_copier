# JDL in JHipster 9.4.0 (source side)

Checked 2026-12-17 against the `generator-jhipster` 9.4.0 installed in `app_base_jh` (`main` @ `7c3c360`; Java 21, Spring Boot 4.1.1, Hibernate/JPA, Liquibase). Every JSON example below was produced by that binary.

## Getting the JSON (preferred path)

JHipster's own parser is the source of truth for JDL. Run it in a scratch directory, never inside a JHipster project working tree (it rewrites `.jhipster/` there):

```bash
mkdir -p <scratch>/jdl && cd <scratch>/jdl
cp <jhipster-project>/.yo-rc.json .            # any monolith .yo-rc.json works
cp <model>.jdl .
<jhipster-project>/node_modules/.bin/jhipster jdl <model>.jdl --json-only --skip-install --force --no-insight
ls .jhipster/                                  # one <Entity>.json per entity
```

`npx generator-jhipster@9.4.0 jdl ...` works too when no project with `node_modules` is at hand (needs network). Without Node at all, convert by hand with the tables below and say so in the report.

Write `paginate X with pagination` (or `with infinite-scroll`). In 9.4.0 a statement starting with `pagination` is a **parse error** ("but found: 'pagination'"), even though `paginate` prints `The paginate option is deprecated, please use pagination instead.` The JSON field is `"pagination": "pagination"`.

## Grammar subset that matters

```jdl
/** Doc comment -> "documentation" */
@Banner                                  // entity annotations -> "annotations": {...}
@Authorities("ROLE_ADMIN,ROLE_X")
@PrimaryKey("pidm,roleGroup,role")
entity Audiencia(GORIROL) {              // (TABLE) -> "entityTableName": "GORIROL"
  @Column("GORIROL_PIDM") pidm Integer required   // field annotations -> "options": {...}
  nombre String required maxlength(100) pattern(/^[A-Z]+$/)
  estado EstadoEstudiante                // enum type -> "fieldValues": "A,B"
}
enum EstadoEstudiante { ACTIVO, INACTIVO }
relationship ManyToOne { Estudiante{programa(nombre) required} to Programa }
relationship OneToMany { Programa{estudiantes} to Estudiante{programa} }
relationship ManyToOne { Solicitud{owner} to User with builtInEntity }
paginate Estudiante with pagination      // or infinite-scroll ("pagination X" does not parse in 9.4.0)
filter Estudiante                        // -> "jpaMetamodelFiltering": true
readOnly Programa
dto * with mapstruct
service Estudiante with serviceImpl
search Programa with elasticsearch
```

Annotation keys are camelCased in the JSON (`@PrimaryKey` -> `primaryKey`, `@BannerRef` -> `bannerRef`). Annotations without a value become `true`.

## Entity JSON (real 9.4.0 output, trimmed)

```json
{
  "annotations": {"authorities": "ROLE_ADMIN", "banner": true, "primaryKey": "pidm,roleGroup,role"},
  "applications": ["*"],
  "documentation": "Estudiante del programa",
  "dto": "mapstruct",
  "entityTableName": "GORIROL",
  "fields": [
    {"fieldName": "nombre", "fieldType": "String",
     "fieldValidateRules": ["required", "maxlength"], "fieldValidateRulesMaxlength": "100"},
    {"fieldName": "estado", "fieldType": "EstadoEstudiante", "fieldValues": "ACTIVO,INACTIVO,GRADUADO"},
    {"fieldName": "pidm", "fieldType": "Integer", "options": {"column": "GORIROL_PIDM"}}
  ],
  "jpaMetamodelFiltering": true,
  "name": "Estudiante",
  "pagination": "pagination",
  "readOnly": true,
  "relationships": [
    {"otherEntityField": "nombre", "otherEntityName": "programa", "relationshipName": "programa",
     "relationshipSide": "left", "relationshipType": "many-to-one", "relationshipValidateRules": "required"}
  ],
  "searchEngine": "elasticsearch",
  "service": "serviceImpl"
}
```

Notes:
- Validation values come as strings (`"100"`); the converter casts them.
- Older generators wrote blobs as `"fieldType": "byte[]"` plus `"fieldTypeBlobContent": "image" | "any" | "text"`; 9.4 writes `ImageBlob`/`AnyBlob`/`TextBlob`/`Blob`. The converter accepts both.
- A relationship to `User` arrives as `"otherEntityName": "user"` (9.4 may also set `relationshipWithBuiltInEntity`).
- `relationshipSide: "left"` is the owner side (holds the FK or the join table).

## Conventions of this template (annotations JHipster ignores but keeps)

| JDL | Meaning in the entity YAML |
| --- | --- |
| `@Banner` on entity | `banner: true`: existing Banner table, `managed=False`, read-only, no migration. Needs `entity Name(TABLE)`, `@Authorities` and `@Column` on every field |
| `@Authorities("ROLE_A,ROLE_B")` | `authorities: [ROLE_A, ROLE_B]` |
| `@PrimaryKey("fieldA,fieldB")` | `primary_key: [fieldA, fieldB]`: FIELD names, only with `@Banner` |
| `@Column("ORACLE_COLUMN")` on field | `column: ORACLE_COLUMN` |
| `@BannerRef` on an Integer/Long field | `type: BannerRef`: PIDM column without FK, resolved to the current SPRIDEN row |

## What JHipster would have generated (for comparison when porting)

For each entity JHipster 9.4 creates, in the Java base: `domain/<Entity>.java` (`@Entity`, `@Table`, `@Column`, Bean Validation annotations, `@ManyToOne`/`@JoinColumn`, `@EmbeddedId` for composite keys), `repository/<Entity>Repository.java` (Spring Data JPA, plus `JpaSpecificationExecutor` with `filter`), `service/` (+ `impl/` with `serviceImpl`, `dto/` and `mapper/` with MapStruct), `web/rest/<Entity>Resource.java` (CRUD under `/api/<plural>`, `HeaderUtil` alert headers, `PaginationUtil` `Link`/`X-Total-Count`), a Liquibase changelog, and React screens under `src/main/webapp/app/entities/<kebab>/`. The Django subtemplate produces the equivalent pieces; see `type-mapping.md`.
