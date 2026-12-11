from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("procedures/", views.procedure_list, name="procedure_list"),
    path("procedures/<slug:slug>/", views.procedure_detail, name="procedure_detail"),
    path("procedures/<slug:slug>/start/", views.start, name="start"),
    path("procedures/<slug:slug>/compare/", views.compare, name="compare"),
    path("documents/<slug:slug>/", views.document_detail, name="document_detail"),
]
