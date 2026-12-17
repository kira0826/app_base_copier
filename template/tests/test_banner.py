from io import StringIO

import pytest
from django.core.management import call_command

from app.core.banner.models import Photo
from app.core.banner.services import find_code_by_id_card, find_full_name_by_id_card, find_photo_by_id_card


@pytest.mark.django_db
def test_code_and_name_for_admin() -> None:
    assert find_code_by_id_card("admin") == "A00000001"
    assert find_full_name_by_id_card("admin") == "Administrador"


@pytest.mark.django_db
def test_unknown_id_card_has_no_code_name_or_photo() -> None:
    assert find_code_by_id_card("nadie") is None
    assert find_full_name_by_id_card("nadie") is None
    assert find_photo_by_id_card("nadie") is None


@pytest.mark.django_db
def test_photo_is_latest_active_and_size_capped() -> None:
    Photo.all_objects.create(nombre="A00000001", consecutivo=1, activa="A", foto=b"old")
    Photo.all_objects.create(nombre="A00000001", consecutivo=2, activa="A", foto=b"new-photo")
    Photo.all_objects.create(nombre="A00000001", consecutivo=3, activa="I", foto=b"inactive")
    assert find_photo_by_id_card("admin") == b"new-photo"
    assert find_photo_by_id_card("admin", max_bytes=4) is None


@pytest.mark.django_db
def test_banner_tables_never_migrated() -> None:
    out = StringIO()
    call_command("makemigrations", "--check", "--dry-run", stdout=out, stderr=out)
    text = out.getvalue().upper()
    for table in ("SPRIDEN", "GORIROL", "APP_USER", "SPBPERS", "ZSRFOTOS"):
        assert table not in text
