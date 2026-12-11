from django.conf import settings


def site(request):
    return {"APP_NAME": "DossierDZ", "STALE_DAYS": settings.STALE_DAYS}
