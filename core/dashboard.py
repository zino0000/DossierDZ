from datetime import timedelta

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from catalog.models import Document, Procedure, Requirement, Source, Variant
from dossiers.models import Dossier, DossierItem

from .models import AuditLog, ErrorReport, SearchLog


@staff_member_required
def dashboard(request):
    now = timezone.now()
    since = now - timedelta(days=30)
    stale_cutoff = (now - timedelta(days=settings.STALE_DAYS)).date()

    counts = {
        "procedures": Procedure.objects.filter(is_active=True).count(),
        "variants": Variant.objects.count(),
        "documents": Document.objects.count(),
        "requirements": Requirement.objects.count(),
        "dossiers": Dossier.objects.count(),
        "dossiers_30d": Dossier.objects.filter(created_at__gte=since).count(),
        "searches_30d": SearchLog.objects.filter(created_at__gte=since, kind="search").count(),
        "open_reports": ErrorReport.objects.filter(status="open").count(),
    }

    recent = SearchLog.objects.filter(created_at__gte=since, kind="search")
    top_searches = recent.values("normalized").annotate(n=Count("id")).order_by("-n")[:8]
    zero_searches = recent.filter(results_count=0).values("normalized").annotate(n=Count("id")).order_by("-n")[:8]

    popular = (
        Procedure.objects.annotate(n=Count("variants__dossiers"))
        .filter(n__gt=0)
        .order_by("-n")[:8]
    )
    max_popular = max([p.n for p in popular], default=1)

    missing_docs = (
        DossierItem.objects.filter(status="pending")
        .values("document__name_ar", "document__name_en")
        .annotate(n=Count("id"))
        .order_by("-n")[:8]
    )
    max_missing = max([m["n"] for m in missing_docs], default=1)

    # average completion per procedure (where users get stuck)
    per_proc = {}
    for d in Dossier.objects.select_related("variant__procedure").prefetch_related("items")[:1000]:
        per_proc.setdefault(d.variant.procedure, []).append(d.progress)
    completion = sorted(
        ({"procedure": p, "avg": int(sum(v) / len(v)), "n": len(v)} for p, v in per_proc.items()),
        key=lambda r: r["avg"],
    )[:8]

    review = Procedure.objects.filter(is_active=True).filter(
        Q(last_verified__isnull=True) | Q(last_verified__lt=stale_cutoff) | Q(status="draft")
    )[:10]
    no_official_source = (
        Requirement.objects.exclude(sources__kind=Source.Kind.OFFICIAL)
        .select_related("variant__procedure", "document")
        .distinct()[:10]
    )
    no_official_count = Requirement.objects.exclude(sources__kind=Source.Kind.OFFICIAL).distinct().count()

    context = {
        "counts": counts,
        "top_searches": top_searches,
        "zero_searches": zero_searches,
        "popular": popular,
        "max_popular": max_popular,
        "missing_docs": missing_docs,
        "max_missing": max_missing,
        "completion": completion,
        "review": review,
        "no_official_source": no_official_source,
        "no_official_count": no_official_count,
        "reports": ErrorReport.objects.filter(status="open").select_related("procedure", "document")[:8],
        "audit": AuditLog.objects.select_related("user")[:10],
    }
    return render(request, "core/dashboard.html", context)
