import json
import time

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.i18n_strings import tr
from core.search import log_search

from . import service


def index(request):
    return render(
        request,
        "assistant/index.html",
        {"has_llm": bool(settings.ANTHROPIC_API_KEY)},
    )


def _rate_limited(request):
    """ASSISTANT_HOURLY_LIMIT questions per hour, per session AND per IP address
    (so dropping cookies does not bypass the limit)."""
    now = time.time()
    stamps = [t for t in request.session.get("assistant_times", []) if now - t < 3600]
    ip = request.META.get("REMOTE_ADDR", "unknown")
    key = f"assistant-ip-{ip}"
    ip_count = cache.get(key, 0)
    if len(stamps) >= settings.ASSISTANT_HOURLY_LIMIT or ip_count >= settings.ASSISTANT_HOURLY_LIMIT * 3:
        request.session["assistant_times"] = stamps
        return True
    stamps.append(now)
    request.session["assistant_times"] = stamps
    cache.set(key, ip_count + 1, 3600)
    return False


@require_POST
def ask(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    question = str(payload.get("question") or "").strip()[:500]
    if len(question) < 2:
        return JsonResponse({"error": tr("assistant_empty")}, status=400)
    if _rate_limited(request):
        return JsonResponse({"error": tr("assistant_limit")}, status=429)
    result = service.answer(question)
    log_search(question, len(result["sources"]), kind="assistant")
    return JsonResponse(result)
