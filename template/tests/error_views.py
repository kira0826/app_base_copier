from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.core.errors.exceptions import BadRequestAlertError


class SampleSerializer(serializers.Serializer[dict[str, str]]):
    name = serializers.CharField(required=True, allow_null=False)


class SampleView(APIView):
    object_name = "sample"

    def post(self, request: Request) -> Response:
        serializer = SampleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data)


@api_view(["GET"])
def not_found(request: Request) -> Response:
    raise NotFound()


@api_view(["GET"])
def boom(request: Request) -> Response:
    raise RuntimeError("boom app.core.secret")


@api_view(["GET"])
def bad_alert(request: Request) -> Response:
    raise BadRequestAlertError("A new estudiante cannot already have an ID", "estudiante", "idexists")
