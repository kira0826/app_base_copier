"""Authorities of a user, like UserServiceImpl.getAuthoritiesByUsername (session login path).

ROLE_USER + APP_ROLE rows of the user for this project (or '*') + Banner audiences (GORIROL).
Cached 300 s / 2000 entries in the "authorities" cache, like USER_AUTHORITIES_CACHE.
"""

import hashlib

from django.core.cache import caches
from django.db.models import Q
from django.db.models.functions import Upper

from app.core.banner.models import Audience, Person
from app.core.security.constants import USER
from app.core.security.models import Role
from config.project import APP_PATH

CACHE_ALIAS = "authorities"


def project_code() -> str:
    """contextPath.replace("/", "").toUpperCase()."""
    return APP_PATH.replace("/", "").upper()


def _cache_key(username: str) -> str:
    return "authorities:" + hashlib.sha256(username.encode("utf-8")).hexdigest()


def _load(username: str) -> frozenset[str]:
    roles = (
        Role.objects.annotate(project_upper=Upper("project"))
        .filter(Q(project_upper=project_code()) | Q(project="*"), user_roles__id_user__username=username)
        .values_list("authority", flat=True)
    )
    pidms = Person.objects.filter(id_card=username).values("pidm")
    audiences = Audience.objects.filter(pidm__in=pidms).values_list("role", flat=True)
    return frozenset({USER, *roles, *audiences})


def get_authorities_by_username(username: str) -> frozenset[str]:
    cache = caches[CACHE_ALIAS]
    key = _cache_key(username)
    cached: frozenset[str] | None = cache.get(key)
    if cached is None:
        cached = _load(username)
        cache.set(key, cached)
    return cached


def clear_cache() -> None:
    caches[CACHE_ALIAS].clear()
