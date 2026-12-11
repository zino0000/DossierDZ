import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse

from catalog.services.engine import weighted_progress


class Dossier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE, related_name="dossiers"
    )
    variant = models.ForeignKey("catalog.Variant", on_delete=models.PROTECT, related_name="dossiers")
    wilaya = models.ForeignKey("locations.Wilaya", null=True, blank=True, on_delete=models.SET_NULL)
    answers = models.JSONField(default=dict, blank=True)  # {question_id: choice_id}
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.variant.procedure.name} - {self.variant.display_name}"

    def get_absolute_url(self):
        return reverse("dossiers:detail", args=[self.pk])

    @property
    def progress(self):
        return weighted_progress((i.priority, i.is_ready) for i in self.items.all())

    @property
    def ready_count(self):
        return sum(1 for i in self.items.all() if i.is_ready)

    @property
    def total_count(self):
        return len(self.items.all())

    @property
    def essential_left(self):
        return sum(1 for i in self.items.all() if i.priority == 3 and not i.is_ready)


class DossierItem(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        READY = "ready", "Ready"

    dossier = models.ForeignKey(Dossier, on_delete=models.CASCADE, related_name="items")
    document = models.ForeignKey("catalog.Document", on_delete=models.PROTECT, related_name="dossier_items")
    requirement = models.ForeignKey("catalog.Requirement", null=True, blank=True, on_delete=models.SET_NULL)
    priority = models.PositiveSmallIntegerField(default=3)  # snapshot of Requirement.priority
    quantity = models.PositiveSmallIntegerField(default=1)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    note = models.CharField(max_length=500, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    ready_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-priority", "id"]

    def __str__(self):
        return f"{self.document} ({self.status})"

    @property
    def is_ready(self):
        return self.status == self.Status.READY
