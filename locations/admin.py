from django.contrib import admin

from .models import Commune, Office, Wilaya


@admin.register(Wilaya)
class WilayaAdmin(admin.ModelAdmin):
    list_display = ("code", "name_ar", "name_en")
    search_fields = ("name_ar", "name_en")


@admin.register(Commune)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ("name_ar", "name_en", "wilaya")
    list_filter = ("wilaya",)
    search_fields = ("name_ar", "name_en")


@admin.register(Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ("name_ar", "kind", "wilaya", "commune", "phone", "last_verified")
    list_filter = ("kind", "wilaya")
    search_fields = ("name_ar", "name_en", "address_ar")
    filter_horizontal = ("procedures",)
