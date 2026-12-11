from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from dossiers.services import claim_session_dossiers


@receiver(user_logged_in)
def claim_on_login(sender, request, user, **kwargs):
    """A guest's dossiers (kept in the session) become the user's on login."""
    if request is not None:
        claim_session_dossiers(request, user)
