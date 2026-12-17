from django.test import RequestFactory

from app.core.pagination import MAX_SIZE, page_request, pagination_headers

SORTABLE = {"id": "id", "fechaIngreso": "fecha_ingreso"}


def test_defaults_and_bounds() -> None:
    factory = RequestFactory()
    assert page_request(factory.get("/api/x"), SORTABLE).size == 20
    capped = page_request(factory.get("/api/x", {"page": "-3", "size": "999999"}), SORTABLE)
    assert (capped.page, capped.size) == (0, MAX_SIZE)
    assert page_request(factory.get("/api/x", {"size": "abc"}), SORTABLE).size == 20


def test_sort_maps_json_names_and_ignores_unknown() -> None:
    request = RequestFactory().get("/api/x", {"sort": ["fechaIngreso,desc", "password,asc"]})
    assert page_request(request, SORTABLE).order_by == ["-fecha_ingreso", "id"]


def test_headers_like_jhipster_pagination_util() -> None:
    request = RequestFactory().get("/api/x", {"page": "1", "size": "2", "sort": "id,asc"})
    headers = pagination_headers(request, page_request(request, SORTABLE), total=5)
    assert headers["X-Total-Count"] == "5"
    links = headers["Link"].split(",<")
    assert [link.rsplit("rel=", 1)[1] for link in links] == ['"next"', '"prev"', '"last"', '"first"']
    assert "page=2&size=2" in links[0]
    assert "sort=id%2Casc" in links[0]


def test_last_page_has_no_next_link() -> None:
    request = RequestFactory().get("/api/x", {"page": "2", "size": "2"})
    links = pagination_headers(request, page_request(request, SORTABLE), total=5)["Link"]
    assert 'rel="next"' not in links
    assert 'rel="prev"' in links
