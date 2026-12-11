from django.utils.translation import get_language

from catalog.models import Document, Procedure

from .models import SearchLog
from .textutils import best_score, normalize

MIN_SCORE = 0.5


def search(query, limit=8):
    """Fuzzy search over procedures and documents.

    Returns (procedures, documents), each a list of (object, score) sorted by score.
    """
    q = normalize(query)
    if not q:
        return [], []
    procedures, documents = [], []
    for p in Procedure.objects.filter(is_active=True).select_related("category"):
        score = best_score(q, [p.name_ar, p.name_en, *p.keyword_list])
        if score >= MIN_SCORE:
            procedures.append((p, score))
    for d in Document.objects.all():
        score = best_score(q, [d.name_ar, d.name_en, *d.keyword_list])
        if score >= MIN_SCORE:
            documents.append((d, score))
    procedures.sort(key=lambda x: -x[1])
    documents.sort(key=lambda x: -x[1])
    return procedures[:limit], documents[:limit]


def log_search(query, results_count, kind="search"):
    q = (query or "").strip()
    if not q:
        return
    SearchLog.objects.create(
        query=q[:300],
        normalized=normalize(q)[:300],
        results_count=results_count,
        kind=kind,
        language=(get_language() or "")[:5],
    )
