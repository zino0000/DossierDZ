from django.conf import settings
from django.db import models


class SearchLog(models.Model):
    KIND = [("search", "search"), ("assistant", "assistant")]
    query = models.CharField(max_length=300)
    normalized = models.CharField(max_length=300, db_index=True)
    results_count = models.PositiveIntegerField(default=0)
    kind = models.CharField(max_length=10, choices=KIND, default="search")
    language = models.CharField(max_length=5, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.query


class ErrorReport(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        RESOLVED = "resolved", "Resolved"

    page_url = models.CharField(max_length=500, blank=True)
    procedure = models.ForeignKey(
        "catalog.Procedure", null=True, blank=True, on_delete=models.SET_NULL, related_name="error_reports"
    )
    document = models.ForeignKey(
        "catalog.Document", null=True, blank=True, on_delete=models.SET_NULL, related_name="error_reports"
    )
    message = models.TextField()
    contact = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.message[:40]}"


class AuditLog(models.Model):
    """Who changed which rule, and when."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=10)  # create / update / delete
    model_name = models.CharField(max_length=60)
    object_id = models.CharField(max_length=40)
    object_repr = models.CharField(max_length=250)
    changes = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} {self.model_name} {self.object_repr}"
