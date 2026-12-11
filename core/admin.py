from django.contrib import admin

from .models import AuditLog, ErrorReport, SearchLog


@admin.action(description="Mark selected reports as resolved")
def resolve(modeladmin, request, queryset):
    queryset.update(status=ErrorReport.Status.RESOLVED)


@admin.register(ErrorReport)
class ErrorReportAdmin(admin.ModelAdmin):
    list_display = ("id", "short", "procedure", "document", "status", "created_at")
    list_filter = ("status",)
    actions = [resolve]

    @admin.display(description="Message")
    def short(self, obj):
        return obj.message[:70]


@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ("query", "results_count", "kind", "language", "created_at")
    list_filter = ("kind", "language")
    search_fields = ("query",)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "action", "model_name", "object_repr")
    list_filter = ("action", "model_name")
    readonly_fields = ("user", "action", "model_name", "object_id", "object_repr", "changes", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
