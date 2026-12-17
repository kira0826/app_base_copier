from app.core.text import normalize_name


def test_normalize_name() -> None:
    assert normalize_name("  JUAN   pérez ") == "Juan Pérez"
    assert normalize_name(None) == ""
    assert normalize_name("   ") == ""
