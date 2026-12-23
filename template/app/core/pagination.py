"""Port of JHipster's PaginationUtil: page/size/sort query parameters, X-Total-Count and Link headers."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import urlencode

from django.http import HttpRequest
from drf_spectacular.utils import OpenApiParameter
from rest_framework.request import Request

DEFAULT_SIZE = 20
MAX_SIZE = 2000  # spring.data.web.pageable.max-page-size

# The same query parameters, described for the OpenAPI schema.
SORT_PARAMETERS = [
    OpenApiParameter("sort", str, many=True, description="`property,asc` or `property,desc`; repeatable"),
]
PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 0"),
    OpenApiParameter("size", int, description=f"Page size (default {DEFAULT_SIZE}, maximum {MAX_SIZE})"),
    *SORT_PARAMETERS,
]


@dataclass(frozen=True)
class PageRequest:
    page: int
    size: int
    order_by: list[str]

    @property
    def offset(self) -> int:
        return self.page * self.size


def _int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


def sort_order(request: Request | HttpRequest, sortable: Mapping[str, str]) -> list[str]:
    """`sort=prop,asc|desc` (repeatable) on JSON names; unknown properties are ignored. Always ends by id."""
    order: list[str] = []
    for raw in request.GET.getlist("sort"):
        prop, _, direction = raw.partition(",")
        attr = sortable.get(prop.strip())
        if attr is None:
            continue
        order.append(("-" if direction.strip().lower() == "desc" else "") + attr)
    if not any(o.lstrip("-") == "id" for o in order):
        order.append("id")
    return order


def page_request(request: Request | HttpRequest, sortable: Mapping[str, str]) -> PageRequest:
    page = max(_int(request.GET.get("page"), 0), 0)
    size = min(max(_int(request.GET.get("size"), DEFAULT_SIZE), 1), MAX_SIZE)
    return PageRequest(page=page, size=size, order_by=sort_order(request, sortable))


def _page_uri(request: Request | HttpRequest, page: int, size: int) -> str:
    params = [(k, v) for k in request.GET for v in request.GET.getlist(k) if k not in ("page", "size")]
    params += [("page", str(page)), ("size", str(size))]
    base = request.build_absolute_uri(request.path)
    return f"{base}?{urlencode(params, safe=',')}".replace(",", "%2C").replace(";", "%3B")


def pagination_headers(request: Request | HttpRequest, page: PageRequest, total: int) -> dict[str, str]:
    total_pages = math.ceil(total / page.size) if page.size else 0
    links: list[str] = []
    if page.page < total_pages - 1:
        links.append(f'<{_page_uri(request, page.page + 1, page.size)}>; rel="next"')
    if page.page > 0:
        links.append(f'<{_page_uri(request, page.page - 1, page.size)}>; rel="prev"')
    links.append(f'<{_page_uri(request, total_pages - 1, page.size)}>; rel="last"')
    links.append(f'<{_page_uri(request, 0, page.size)}>; rel="first"')
    return {"X-Total-Count": str(total), "Link": ",".join(links)}
