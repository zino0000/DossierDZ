from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext_lazy  # noqa: F401  (kept for admin messages)

from core.i18n_strings import tr
from dossiers.services import create_dossier, remember_dossier
from locations.models import Wilaya

from .models import Category, Document, Procedure, Requirement, Variant
from .services.engine import applicable_questions, prerequisite_chain, resolve_requirements


def procedure_list(request):
    cat_slug = request.GET.get("category", "")
    categories = Category.objects.all()
    procedures = Procedure.objects.filter(is_active=True).select_related("category")
    if cat_slug:
        procedures = procedures.filter(category__slug=cat_slug)
    return render(
        request,
        "catalog/procedure_list.html",
        {"categories": categories, "procedures": procedures, "active_category": cat_slug},
    )


def procedure_detail(request, slug):
    procedure = get_object_or_404(Procedure.objects.select_related("category"), slug=slug, is_active=True)
    variants = list(procedure.variants.filter(is_active=True))
    questions = procedure.questions.prefetch_related("choices")
    sources = procedure.sources.all()
    return render(
        request,
        "catalog/procedure_detail.html",
        {
            "procedure": procedure,
            "variants": variants,
            "questions": questions,
            "sources": sources,
            "prerequisites": prerequisite_chain(procedure),
            "unlocks": procedure.unlocks.filter(is_active=True),
            "can_compare": len(variants) >= 2,
        },
    )


def start(request, slug):
    """Wizard: pick the case + answer the questions -> create a dossier."""
    procedure = get_object_or_404(Procedure, slug=slug, is_active=True)
    variants = list(procedure.variants.filter(is_active=True))
    questions = list(procedure.questions.prefetch_related("choices", "variants"))
    for q in questions:
        ids = [str(v.id) for v in q.variants.all()]
        q.variant_ids_csv = ",".join(ids) if ids else "all"
        q.selected = request.POST.get(f"q_{q.id}", "") if request.method == "POST" else ""
    wilayas = Wilaya.objects.all()
    errors = []
    posted = request.POST if request.method == "POST" else request.GET
    selected_variant_id = posted.get("variant", "")
    if not selected_variant_id and request.GET.get("case"):
        match = next((v for v in variants if v.code == request.GET["case"]), None)
        selected_variant_id = str(match.id) if match else ""

    if request.method == "POST":
        variant = next((v for v in variants if str(v.id) == selected_variant_id), None)
        if variant is None:
            errors.append(tr("wizard_error_variant"))
        selected = {}
        if variant:
            for q in applicable_questions(procedure, variant):
                raw = request.POST.get(f"q_{q.id}", "")
                choice = next((c for c in q.choices.all() if str(c.id) == raw), None)
                if choice is None:
                    errors.append(f"{tr('wizard_error_answer')}: {q.text}")
                else:
                    selected[q.id] = choice.id
        if not errors:
            raw_wilaya = request.POST.get("wilaya", "")
            wilaya = Wilaya.objects.filter(pk=raw_wilaya).first() if raw_wilaya.isdigit() else None
            dossier = create_dossier(variant, selected, wilaya, request.user)
            remember_dossier(request, dossier)
            return redirect(dossier)

    return render(
        request,
        "catalog/start.html",
        {
            "procedure": procedure,
            "variants": variants,
            "questions": questions,
            "wilayas": wilayas,
            "errors": errors,
            "selected_variant_id": selected_variant_id,
            "posted": request.POST if request.method == "POST" else {},
            "selected_wilaya": posted.get("wilaya", ""),
        },
    )


def compare(request, slug):
    procedure = get_object_or_404(Procedure, slug=slug, is_active=True)
    variants = list(procedure.variants.filter(is_active=True))
    by_code = {v.code: v for v in variants}
    a = by_code.get(request.GET.get("a")) or (variants[0] if variants else None)
    b = by_code.get(request.GET.get("b")) or next((v for v in variants if v != a), None)
    rows, fees = [], None
    if a and b:
        def load(variant):
            reqs = variant.requirements.select_related("document").prefetch_related("conditions")
            return {r.document_id: r for r in reqs}

        ra, rb = load(a), load(b)
        doc_ids = list(dict.fromkeys(list(ra.keys()) + list(rb.keys())))
        docs = {d.id: d for d in Document.objects.filter(id__in=doc_ids)}
        for did in doc_ids:
            rows.append(
                {
                    "document": docs[did],
                    "a": ra.get(did),
                    "b": rb.get(did),
                    "same": did in ra and did in rb,
                }
            )
        rows.sort(key=lambda r: (not r["same"], r["document"].name))
    return render(
        request,
        "catalog/compare.html",
        {"procedure": procedure, "variants": variants, "a": a, "b": b, "rows": rows},
    )


def document_detail(request, slug):
    document = get_object_or_404(Document, slug=slug)
    used_in = (
        Requirement.objects.filter(document=document)
        .select_related("variant__procedure")
        .order_by("variant__procedure__name_ar")
    )
    procedures = {}
    for r in used_in:
        procedures.setdefault(r.variant.procedure, []).append(r.variant)
    return render(
        request,
        "catalog/document_detail.html",
        {
            "document": document,
            "procedures": procedures,
            "requires": document.requires.all(),
            "required_by": document.required_by.all(),
            "sources": document.sources.all(),
        },
    )
