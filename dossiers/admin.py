from django.contrib import admin

from .models import Dossier, DossierItem


class DossierItemInline(admin.TabularInline):
    model = DossierItem
    extra = 0
    can_delete = False
    readonly_fields = ("document", "priority", "quantity", "status", "note", "expiry_date")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Dossier)
class DossierAdmin(admin.ModelAdmin):
    list_display = ("__str__", "user", "wilaya", "created_at", "progress")
    list_filter = ("variant__procedure", "wilaya")
    readonly_fields = ("id", "user", "variant", "wilaya", "answers", "created_at", "updated_at")
    inlines = [DossierItemInline]

    def has_add_permission(self, request):
        return False
