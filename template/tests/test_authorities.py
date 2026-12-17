import pytest

from app.core.security import authorities
from app.core.security.authorities import get_authorities_by_username, project_code
from config.project import APP_PATH


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    authorities.clear_cache()


@pytest.mark.django_db
def test_admin_has_user_and_admin_roles() -> None:
    assert get_authorities_by_username("admin") == {"ROLE_USER", "ROLE_ADMIN"}


@pytest.mark.django_db
def test_student_gets_banner_audience() -> None:
    assert get_authorities_by_username("estudiante_pre") == {"ROLE_USER", "ESTUDIANTE_PRE"}


@pytest.mark.django_db
def test_unknown_user_gets_only_role_user() -> None:
    assert get_authorities_by_username("nadie") == {"ROLE_USER"}


def test_project_code_from_context_path() -> None:
    """contextPath without slashes, upper case (/mi_portal -> MI_PORTAL)."""
    assert project_code() == APP_PATH.removeprefix("/").upper()
    assert "/" not in project_code()


@pytest.mark.django_db
def test_role_of_other_project_is_ignored() -> None:
    from app.core.security.models import Role, UserRecord, UserRole

    other = Role.objects.create(id_role=9001, authority="ROLE_OTRO", project="otro_proyecto")
    mine = Role.objects.create(id_role=9002, authority="ROLE_MIO", project=APP_PATH.removeprefix("/"))
    user = UserRecord.objects.get(username="user")
    UserRole.objects.create(id_user=user, id_role=other)
    UserRole.objects.create(id_user=user, id_role=mine)
    assert get_authorities_by_username("user") == {"ROLE_USER", "ROLE_MIO"}


@pytest.mark.django_db
def test_authorities_are_cached(django_assert_num_queries) -> None:  # type: ignore[no-untyped-def]
    get_authorities_by_username("admin")
    with django_assert_num_queries(0):
        assert "ROLE_ADMIN" in get_authorities_by_username("admin")
