from django.db import models

from core.utils import bilingual


class Wilaya(models.Model):
    code = models.PositiveSmallIntegerField(unique=True)
    name_ar = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100, blank=True)

    name = bilingual("name")

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "wilayas"

    def __str__(self):
        return f"{self.code:02d} - {self.name}"


class Commune(models.Model):
    wilaya = models.ForeignKey(Wilaya, on_delete=models.CASCADE, related_name="communes")
    name_ar = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)

    name = bilingual("name")

    class Meta:
        ordering = ["wilaya__code", "name_ar"]

    def __str__(self):
        return f"{self.name} ({self.wilaya.code:02d})"


class Office(models.Model):
    class Kind(models.TextChoices):
        APC = "apc", "Commune (APC)"
        DAIRA = "daira", "Daïra"
        WILAYA = "wilaya", "Wilaya"
        CONSULATE = "consulate", "Consulate"
        ONLINE = "online", "Online service"
        OTHER = "other", "Other"

    name_ar = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200, blank=True)
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.OTHER)
    wilaya = models.ForeignKey(
        Wilaya, null=True, blank=True, on_delete=models.CASCADE, related_name="offices",
        help_text="Leave empty for national / online offices",
    )
    commune = models.ForeignKey(Commune, null=True, blank=True, on_delete=models.SET_NULL, related_name="offices")
    address_ar = models.TextField(blank=True)
    address_en = models.TextField(blank=True)
    phone = models.CharField(max_length=60, blank=True)
    hours = models.CharField(max_length=200, blank=True)
    map_url = models.URLField(max_length=500, blank=True, help_text="Paste a Google Maps link")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    procedures = models.ManyToManyField(
        "catalog.Procedure", blank=True, related_name="offices",
        help_text="Empty = handles every procedure",
    )
    source = models.ForeignKey("catalog.Source", null=True, blank=True, on_delete=models.SET_NULL)
    last_verified = models.DateField(null=True, blank=True)

    name = bilingual("name")
    address = bilingual("address")

    class Meta:
        ordering = ["wilaya__code", "name_ar"]

    def __str__(self):
        return self.name
