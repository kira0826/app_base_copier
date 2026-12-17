"""Entity apps are discovered from app/entities/<name>/apps.py: generating an entity needs no edits elsewhere."""

from importlib import import_module
from pathlib import Path

from django.apps import apps
from django.urls import URLPattern, URLResolver, include, path

ENTITIES_PACKAGE = "app.entities"


def discover_entity_apps(entities_dir: Path) -> list[str]:
    if not entities_dir.is_dir():
        return []
    return [
        f"{ENTITIES_PACKAGE}.{child.name}"
        for child in sorted(entities_dir.iterdir())
        if child.is_dir() and (child / "apps.py").is_file()
    ]


def entity_urlpatterns() -> list[URLPattern | URLResolver]:
    """api/ routes of every installed entity app that has a urls module."""
    patterns: list[URLPattern | URLResolver] = []
    for config in apps.get_app_configs():
        if not config.name.startswith(ENTITIES_PACKAGE + "."):
            continue
        try:
            import_module(f"{config.name}.urls")
        except ModuleNotFoundError:
            continue
        patterns.append(path("api/", include(f"{config.name}.urls")))
    return patterns
