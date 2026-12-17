# Copier 9.19.1 for entity generation (target side)

Behavior below was checked on 2026-12-17 with `uvx --from copier==9.19.1 copier` on a throwaway template. Target project: Python 3.14, Django 6.1, DRF 3.18.

## Generate one entity

```bash
copier copy --trust \
  --data-file /abs/path/estudiante.yml \
  --answers-file .copier-answers.entity-estudiante.yml \
  /ABS/path/to/app_base_copier  <project-dir>
```

- `--data-file` accepts the whole YAML, including nested lists: the subtemplate declares `fields` and `relationships` as questions of `type: yaml`.
- The template path is the **repository root**, the same one used to create the project. Its `copier.yml` switches to the entity subtemplate (`_subdirectory: entity/template`) when the data has an `entity` key, and sets `_answers_file: .copier-answers.entity-<kebab>.yml`, so each entity keeps its own answers file. Passing `--answers-file` explicitly is harmless and makes the intent visible.
- Why not a separate `entity/copier.yml`: Copier only records `_commit` when the template path is a git repository root. A template in a subdirectory is copied as plain files and `copier update` then fails with `Cannot update because cannot obtain old template references`.
- `--trust` is needed because the subtemplate may run tasks.
- The project must be a git repository; commit before generating so the change is reviewable.

## The template path must be absolute or a URL

Copier records `_src_path` in the answers file exactly as given. With a relative path (`.`, `../app_base_copier`) `copier update` later fails with `Updating is only supported in git-tracked templates.` because it resolves the path from the project. Always pass an absolute path or a git URL.

## Update one entity when the subtemplate improves

```bash
cd <project-dir>
git status --short          # must be clean
copier update --trust --defaults --answers-file .copier-answers.entity-estudiante.yml
```

Only that entity's files change; other entities keep their `_commit`. Copier does a three-way merge, so hand edits survive unless they conflict (then it leaves conflict markers or `.rej` files). The template must be a git repo with tags (`v1`, `v2`, ...); update moves to the latest tag unless `--vcs-ref` is given.

## Change an entity definition

Edit the answers file (or the original YAML) and run `copier update ... --data-file new.yml`. New or changed fields also need `uv run python manage.py makemigrations` in the project, because the subtemplate only ships the initial migration.

## Dry run

`copier copy --pretend ...` renders without writing: use it to check that the YAML is accepted before touching the project.
