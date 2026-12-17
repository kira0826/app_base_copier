from pathlib import Path

from app.core.entities_registry import discover_entity_apps


def test_discover_entity_apps(tmp_path: Path) -> None:
    for name in ("b", "a"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "apps.py").write_text("", encoding="utf-8")
    (tmp_path / "c").mkdir()
    (tmp_path / "__pycache__").mkdir()
    assert discover_entity_apps(tmp_path) == ["app.entities.a", "app.entities.b"]


def test_discover_entity_apps_missing_dir(tmp_path: Path) -> None:
    assert discover_entity_apps(tmp_path / "nope") == []
