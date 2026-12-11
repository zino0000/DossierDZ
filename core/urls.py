from django.urls import path

from . import dashboard, views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.search_view, name="search"),
    path("search/suggest/", views.suggest, name="suggest"),
    path("about/", views.about, name="about"),
    path("report/", views.report_error, name="report"),
    path("dashboard/", dashboard.dashboard, name="dashboard"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="sw"),
    path("offline/", views.offline, name="offline"),
]
