from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "DossierDZ"
admin.site.site_title = "DossierDZ"
admin.site.index_title = "لوحة التحكم / Administration"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),
    path("api/", include("api.urls")),
    path("accounts/", include("accounts.urls")),
    path("dossiers/", include("dossiers.urls")),
    path("assistant/", include("assistant.urls")),
    path("", include("catalog.urls")),
    path("", include("core.urls")),
]
