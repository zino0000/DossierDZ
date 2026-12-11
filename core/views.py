from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.db.models import Count, Q
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalog.models import Category, Document, Procedure

from .i18n_strings import tr
from .models import ErrorReport
from .search import log_search, search


def home(request):
    categories = Category.objects.annotate(
        n=Count("procedures", filter=Q(procedures__is_active=True))
    ).filter(n__gt=0)
    popular = (
        Procedure.objects.filter(is_active=True)
        .annotate(n=Count("variants__dossiers"))
        .order_by("-n", "order")
        .select_related("category")[:6]
    )
    return render(request, "core/home.html", {"categories": categories, "popular": popular})


def search_view(request):
    query = (request.GET.get("q") or "").strip()
    procedures, documents = search(query)
    if query:
        log_search(query, len(procedures) + len(documents))
    return render(
        request,
        "core/search.html",
        {"query": query, "procedures": procedures, "documents": documents,
         "total": len(procedures) + len(documents)},
    )


def suggest(request):
    query = (request.GET.get("q") or "").strip()
    procedures, documents = search(query, limit=5)
    data = [{"label": p.name, "url": p.get_absolute_url(), "type": "procedure"} for p, _ in procedures]
    data += [{"label": d.name, "url": d.get_absolute_url(), "type": "document"} for d, _ in documents[:3]]
    return JsonResponse({"results": data})


def about(request):
    return render(request, "core/about.html")


@require_POST
def report_error(request):
    if request.POST.get("website"):  # honeypot field, bots fill it in
        return redirect("core:home")
    message = (request.POST.get("message") or "").strip()
    next_url = request.POST.get("page_url") or reverse("core:home")
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ) or not next_url.startswith("/"):
        next_url = reverse("core:home")
    if message:
        ErrorReport.objects.create(
            page_url=next_url[:500],
            procedure=Procedure.objects.filter(slug=request.POST.get("procedure", "")).first(),
            document=Document.objects.filter(slug=request.POST.get("document", "")).first(),
            message=message[:2000],
            contact=(request.POST.get("contact") or "")[:200],
        )
        messages.success(request, tr("report_thanks"))
    return redirect(next_url)


def manifest(request):
    lang = "ar" if request.LANGUAGE_CODE.startswith("ar") else "en"
    data = {
        "name": "DossierDZ",
        "short_name": "DossierDZ",
        "description": tr("home_subtitle", lang),
        "start_url": "/",
        "display": "standalone",
        "background_color": "#f6f2ec",
        "theme_color": "#171614",
        "lang": lang,
        "dir": "rtl" if lang == "ar" else "ltr",
        "icons": [
            {"src": "/static/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/static/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    return JsonResponse(data, content_type="application/manifest+json")


def service_worker(request):
    path = Path(settings.BASE_DIR) / "static" / "js" / "sw.js"
    if not path.exists():
        raise Http404
    response = FileResponse(open(path, "rb"), content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    return response


def offline(request):
    return render(request, "core/offline.html")
