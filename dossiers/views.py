from datetime import date

from django.contrib import messages
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from catalog.services.engine import prerequisite_chain
from core.i18n_strings import tr
from core.utils import current_lang, pick
from locations.models import Office

from .ics import build_ics
from .models import Dossier, DossierItem
from .pdf import build_pdf
from .services import SESSION_KEY


def visible_dossiers(request):
    q = Q(pk__in=request.session.get(SESSION_KEY, []))
    if request.user.is_authenticated:
        q |= Q(user=request.user)
    return Dossier.objects.filter(q).select_related("variant__procedure", "wilaya")


def _get(request, pk):
    return get_object_or_404(visible_dossiers(request), pk=pk)


def dossier_list(request):
    dossiers = visible_dossiers(request).prefetch_related("items")
    return render(request, "dossiers/list.html", {"dossiers": dossiers})


def _offices_for(dossier):
    procedure = dossier.variant.procedure
    qs = Office.objects.filter(Q(wilaya=dossier.wilaya) | Q(wilaya__isnull=True)) if dossier.wilaya else \
        Office.objects.filter(wilaya__isnull=True)
    return qs.filter(Q(procedures__isnull=True) | Q(procedures=procedure)).distinct().select_related("wilaya")


def _collect_sources(dossier):
    procedure = dossier.variant.procedure
    sources = {s.pk: s for s in procedure.sources.all()}
    for item in dossier.items.select_related("requirement").all():
        if item.requirement_id:
            for s in item.requirement.sources.all():
                sources.setdefault(s.pk, s)
    return list(sources.values())


def dossier_detail(request, pk):
    dossier = _get(request, pk)
    items = list(
        dossier.items.select_related("document", "requirement").prefetch_related("document__requires")
    )
    today = date.today()
    for item in items:
        item.days_left = (item.expiry_date - today).days if item.expiry_date else None
        item.needs_first = list(item.document.requires.all())
    procedure = dossier.variant.procedure
    return render(
        request,
        "dossiers/detail.html",
        {
            "dossier": dossier,
            "items": items,
            "procedure": procedure,
            "variant": dossier.variant,
            "offices": _offices_for(dossier),
            "sources": _collect_sources(dossier),
            "prerequisites": prerequisite_chain(procedure),
            "essential_left": dossier.essential_left,
        },
    )


@require_POST
def item_update(request, pk, item_id):
    dossier = _get(request, pk)
    item = get_object_or_404(dossier.items, pk=item_id)
    if "toggle" in request.POST:
        if item.status == DossierItem.Status.PENDING:
            item.status, item.ready_at = DossierItem.Status.READY, timezone.now()
        else:
            item.status, item.ready_at = DossierItem.Status.PENDING, None
    if "note" in request.POST:
        item.note = request.POST["note"][:500]
    if "expiry_date" in request.POST:
        try:
            item.expiry_date = parse_date(request.POST["expiry_date"] or "") or None
        except ValueError:  # well-formed but impossible date, e.g. 2027-13-45
            item.expiry_date = None
    item.save()
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        dossier = _get(request, pk)
        return JsonResponse(
            {
                "status": item.status,
                "progress": dossier.progress,
                "ready": dossier.ready_count,
                "total": dossier.total_count,
                "essential_left": dossier.essential_left,
            }
        )
    return redirect(dossier)


@require_POST
def dossier_delete(request, pk):
    dossier = _get(request, pk)
    dossier.delete()
    messages.success(request, tr("dossier_deleted"))
    return redirect("dossiers:list")


def dossier_pdf(request, pk):
    dossier = _get(request, pk)
    lang = current_lang()
    procedure = dossier.variant.procedure
    items = list(dossier.items.select_related("document"))
    offices = []
    for o in _offices_for(dossier):
        parts = [o.name, o.address, o.phone, o.hours]
        offices.append(" - ".join(p for p in parts if p))
    sources = [{"title": s.title or s.url, "url": s.url} for s in _collect_sources(dossier)]
    if procedure.official_url:
        sources.insert(0, {"title": tr("official_link"), "url": procedure.official_url})
    data = {
        "heading": tr("pdf_heading"),
        "title": f"{procedure.name} - {dossier.variant.display_name}",
        "subtitle": f"{tr('last_verified')}: {procedure.last_verified or tr('never_verified')}"
                    + (f"  |  {dossier.wilaya.name}" if dossier.wilaya else ""),
        "progress_text": f"{tr('progress')}: {dossier.ready_count}/{dossier.total_count} ({dossier.progress}%)",
        "headers": [tr("pdf_col_done"), tr("pdf_col_doc"), tr("pdf_col_priority"), tr("pdf_col_qty"), tr("pdf_col_note")],
        "items": [
            {
                "ready": i.is_ready,
                "name": i.document.name,
                "priority": tr(f"priority_{i.priority}"),
                "quantity": i.quantity,
                "note": i.note or (pick(i.requirement, "note") if i.requirement_id else ""),
            }
            for i in items
        ],
        "offices": offices or ([procedure.where] if procedure.where else []),
        "sources": sources,
        "disclaimer": tr("disclaimer_full"),
        "labels": {"offices": tr("offices_title"), "sources": tr("sources_title"), "qr": tr("pdf_qr")},
    }
    qr_url = request.build_absolute_uri(procedure.get_absolute_url())
    pdf = build_pdf(data, lang=lang, qr_url=qr_url)
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="dossierdz-{procedure.slug}-{dossier.variant.code}.pdf"'
    return response


def dossier_ics(request, pk):
    dossier = _get(request, pk)
    procedure = dossier.variant.procedure
    events = [
        {
            "uid": f"{dossier.pk}-{item.pk}",
            "summary": f"{tr('ics_expires')}: {item.document.name}",
            "description": f"{procedure.name} - {dossier.variant.display_name}",
            "date": item.expiry_date,
        }
        for item in dossier.items.select_related("document").exclude(expiry_date__isnull=True)
    ]
    if not events:
        messages.info(request, tr("ics_none"))
        return redirect(dossier)
    response = HttpResponse(build_ics(events), content_type="text/calendar; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="dossierdz-{procedure.slug}.ics"'
    return response
