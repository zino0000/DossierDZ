from django.db import transaction

from catalog.services.engine import resolve_requirements

from .models import Dossier, DossierItem

SESSION_KEY = "dossier_ids"


def create_dossier(variant, selected, wilaya, user):
    """selected: {question_id: choice_id}. Builds the dossier and its checklist."""
    with transaction.atomic():
        dossier = Dossier.objects.create(
            variant=variant,
            wilaya=wilaya,
            user=user if getattr(user, "is_authenticated", False) else None,
            answers={str(k): v for k, v in selected.items()},
        )
        items = [
            DossierItem(
                dossier=dossier,
                document=req.document,
                requirement=req,
                priority=req.priority,
                quantity=req.quantity,
            )
            for req in resolve_requirements(variant, selected)
        ]
        DossierItem.objects.bulk_create(items)
    return dossier


def remember_dossier(request, dossier):
    """Guests keep their dossiers in the session; they are claimed at login."""
    ids = list(request.session.get(SESSION_KEY, []))
    value = str(dossier.pk)
    if value not in ids:
        ids.append(value)
    request.session[SESSION_KEY] = ids


def claim_session_dossiers(request, user):
    ids = request.session.get(SESSION_KEY, [])
    if ids:
        Dossier.objects.filter(pk__in=ids, user__isnull=True).update(user=user)
