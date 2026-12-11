"""Grounded assistant: it only answers from the DossierDZ database.

Retrieval = the same fuzzy search used by the site. If an Anthropic API key is
configured the matched records are given to the model as the *only* allowed
context; without a key a plain, deterministic summary is returned instead.
"""
from django.conf import settings
from django.urls import reverse

from core.i18n_strings import tr
from core.search import search
from core.textutils import normalize

MAX_CONTEXT_CHARS = 7000

SYSTEM_PROMPT = (
    "You are the assistant of DossierDZ, an unofficial guide to Algerian administrative procedures. "
    "Answer ONLY from the CONTEXT block. If the context does not contain the answer, say you do not "
    "know and suggest checking the official source; never guess, never invent documents, fees, "
    "deadlines or addresses. Reply in the same language as the question (Arabic or English). "
    "Be short and practical; use a short list for documents. Mention when a record is a draft "
    "(status=draft) or was never verified, and remind the user that the administration has the final word."
)


def _requirement_line(req):
    parts = [f"- {req.document.name_ar}"]
    if req.document.name_en:
        parts.append(f"({req.document.name_en})")
    parts.append(f"[priority={req.get_priority_display()}, quantity={req.quantity}]")
    conditions = [f"{c.question.key}={c.key}" for c in req.conditions.all()]
    if conditions:
        parts.append("only if " + ", ".join(conditions))
    note = req.note_ar or req.note_en
    if note:
        parts.append(f"note: {note}")
    return " ".join(parts)


def procedure_context(procedure):
    lines = [
        f"PROCEDURE: {procedure.name_ar} / {procedure.name_en} (status={procedure.status}, "
        f"last_verified={procedure.last_verified or 'never'})",
    ]
    if procedure.summary_ar or procedure.summary_en:
        lines.append(procedure.summary_ar or procedure.summary_en)
    if procedure.where_ar or procedure.where_en:
        lines.append("Where to submit: " + (procedure.where_ar or procedure.where_en))
    if procedure.official_url:
        lines.append("Official link: " + procedure.official_url)
    for pre in procedure.prerequisites.all():
        lines.append(f"Do first: {pre.name_ar}")
    for variant in procedure.variants.filter(is_active=True):
        lines.append(f"CASE: {variant.display_name} ({variant.code})")
        if variant.fee_ar or variant.fee_en:
            lines.append("Fee: " + (variant.fee_ar or variant.fee_en))
        for req in variant.requirements.select_related("document").prefetch_related("conditions__question"):
            lines.append(_requirement_line(req))
    return "\n".join(lines)


def document_context(document):
    lines = [f"DOCUMENT: {document.name_ar} / {document.name_en}"]
    if document.description_ar or document.description_en:
        lines.append(document.description_ar or document.description_en)
    if document.where_ar or document.where_en:
        lines.append("Where to get it: " + (document.where_ar or document.where_en))
    if document.validity_months:
        lines.append(f"Valid for {document.validity_months} months")
    return "\n".join(lines)


def build_context(question):
    """Returns (context_text, sources) for the best matches, or ('', [])."""
    procedures, documents = search(question, limit=3)
    chunks, sources = [], []
    for proc, _ in procedures:
        chunks.append(procedure_context(proc))
        sources.append({"title": proc.name, "url": proc.get_absolute_url()})
        if proc.official_url:
            sources.append({"title": f"{proc.name} ({tr('official_link')})", "url": proc.official_url})
    for doc, _ in documents[:2]:
        chunks.append(document_context(doc))
        sources.append({"title": doc.name, "url": doc.get_absolute_url()})
    text = "\n\n".join(chunks)[:MAX_CONTEXT_CHARS]
    return text, sources


def fallback_answer(question, sources):
    """No language model: point to the matching pages."""
    if not sources:
        return tr("assistant_no_info")
    lines = [tr("assistant_fallback_intro")]
    lines += [f"• {s['title']}" for s in sources[:4]]
    lines.append(tr("assistant_fallback_note"))
    return "\n".join(lines)


def llm_answer(question, context):
    import anthropic

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=settings.ASSISTANT_MODEL,
        max_tokens=700,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"}],
    )
    return "".join(block.text for block in message.content if getattr(block, "type", "") == "text").strip()


def answer(question):
    """Returns {"answer", "sources", "mode"}."""
    context, sources = build_context(question)
    if not context:
        return {"answer": tr("assistant_no_info"), "sources": [], "mode": "none"}
    if settings.ANTHROPIC_API_KEY:
        try:
            return {"answer": llm_answer(question, context), "sources": sources, "mode": "llm"}
        except Exception:  # network, quota, invalid key... never break the page
            pass
    return {"answer": fallback_answer(question, sources), "sources": sources, "mode": "fallback"}


def question_key(question):
    return normalize(question)[:300]
