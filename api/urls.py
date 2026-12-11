from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("procedures/", views.ProcedureList.as_view(), name="procedure_list"),
    path("procedures/<slug:slug>/", views.ProcedureDetail.as_view(), name="procedure_detail"),
    path("documents/", views.DocumentList.as_view(), name="document_list"),
    path("documents/<slug:slug>/", views.DocumentDetail.as_view(), name="document_detail"),
    path("resolve/", views.Resolve.as_view(), name="resolve"),
]
