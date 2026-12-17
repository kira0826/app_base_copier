"""Banner lookups by id card (SPBPERS_SSN), the username in the identity provider."""

from django.db.models import Func, IntegerField

from app.core.banner.models import Person, Photo, Spriden


class LobLength(Func):
    function = "DBMS_LOB.GETLENGTH"
    output_field = IntegerField()


def find_code_by_id_card(id_card: str) -> str | None:
    pidms = Person.objects.filter(id_card=id_card).values("pidm")
    return Spriden.objects.filter(pidm__in=pidms).values_list("code", flat=True).first()


def find_full_name_by_id_card(id_card: str) -> str | None:
    return Person.objects.filter(id_card=id_card).values_list("legal_name", flat=True).first()


def find_photo_by_id_card(id_card: str, max_bytes: int = 5_000_000) -> bytes | None:
    """Latest active photo (max CONSECUTIVO) for the person's SPRIDEN_ID; None when larger than max_bytes (SEC-12)."""
    code = find_code_by_id_card(id_card)
    if code is None:
        return None
    latest = (
        Photo.objects.filter(nombre=code)
        .annotate(size=LobLength("foto"))
        .order_by("-consecutivo")
        .values_list("consecutivo", "size")
        .first()
    )
    if latest is None:
        return None
    consecutivo, size = latest
    if size is None or size > max_bytes:
        return None
    data = Photo.objects.filter(nombre=code, consecutivo=consecutivo).values_list("foto", flat=True).first()
    return bytes(data) if data is not None else None
