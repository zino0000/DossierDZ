from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Document, Procedure, Variant
from catalog.services.engine import resolve_requirements

from .serializers import (
    DocumentSerializer,
    ProcedureDetailSerializer,
    ProcedureListSerializer,
    RequirementOutSerializer,
    ResolveInputSerializer,
)


class ProcedureList(generics.ListAPIView):
    queryset = Procedure.objects.filter(is_active=True).select_related("category")
    serializer_class = ProcedureListSerializer


class ProcedureDetail(generics.RetrieveAPIView):
    queryset = Procedure.objects.filter(is_active=True).prefetch_related(
        "variants", "questions__choices", "questions__variants", "sources"
    )
    serializer_class = ProcedureDetailSerializer
    lookup_field = "slug"


class DocumentList(generics.ListAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer


class DocumentDetail(generics.RetrieveAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    lookup_field = "slug"


class Resolve(APIView):
    """POST {"variant": 1, "answers": {"<question_id>": <choice_id>}} -> checklist."""

    def post(self, request):
        data = ResolveInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        variant = get_object_or_404(
            Variant, pk=data.validated_data["variant"], is_active=True, procedure__is_active=True
        )
        selected = {int(k): v for k, v in data.validated_data["answers"].items()}
        reqs = resolve_requirements(variant, selected)
        return Response(
            {
                "procedure": variant.procedure.slug,
                "variant": variant.code,
                "count": len(reqs),
                "total_weight": sum(r.priority for r in reqs),
                "documents": RequirementOutSerializer(reqs, many=True).data,
            }
        )
