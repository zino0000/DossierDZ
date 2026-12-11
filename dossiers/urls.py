from django.urls import path

from . import views

app_name = "dossiers"

urlpatterns = [
    path("", views.dossier_list, name="list"),
    path("<uuid:pk>/", views.dossier_detail, name="detail"),
    path("<uuid:pk>/item/<int:item_id>/", views.item_update, name="item"),
    path("<uuid:pk>/delete/", views.dossier_delete, name="delete"),
    path("<uuid:pk>/pdf/", views.dossier_pdf, name="pdf"),
    path("<uuid:pk>/calendar.ics", views.dossier_ics, name="ics"),
]
