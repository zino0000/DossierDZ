from django.conf import settings
from django.db import models
from django.urls import reverse

from core.i18n_strings import tr
from core.textutils import split_keywords
from core.utils import bilingual, is_stale, pick


class Source(models.Model):
    """An official (or not) reference a rule is based on."""

    class Kind(models.TextChoices):
        OFFICIAL = "official", "Official (government)"
        CONSULAR = "consular", "Consular / embassy"
        MEDIA = "media", "Press / media"
        UNOFFICIAL = "unofficial", "Unofficial (blog, forum)"

    title_ar = models.CharField(max_length=200, blank=True)
    title_en = models.CharField(max_length=200, blank=True)
    url = models.URLField(max_length=500)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.OFFICIAL)
    last_verified = models.DateField(null=True, blank=True)

    title = bilingual("title")

    class Meta:
        ordering = ["kind", "title_en"]

    def __str__(self):
        return self.title or self.url

    @property
    def is_official(self):
        return self.kind == self.Kind.OFFICIAL


class Category(models.Model):
    slug = models.SlugField(unique=True)
    name_ar = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)
    icon = models.CharField(max_length=32, blank=True, help_text="Icon name from core/icons.py, e.g. id-card")
    order = models.PositiveSmallIntegerField(default=0)

    name = bilingual("name")

    class Meta:
        ordering = ["order", "id"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Procedure(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft (to verify)"
        VERIFIED = "verified", "Verified"

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="procedures")
    slug = models.SlugField(unique=True, help_text="Latin letters, e.g. biometric-passport")
    name_ar = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200, blank=True)
    summary_ar = models.TextField(blank=True)
    summary_en = models.TextField(blank=True)
    eligibility_ar = models.TextField(blank=True, help_text="Who can apply / conditions")
    eligibility_en = models.TextField(blank=True)
    where_ar = models.TextField(blank=True, help_text="Where to submit the file")
    where_en = models.TextField(blank=True)
    official_url = models.URLField(max_length=500, blank=True)
    sources = models.ManyToManyField(Source, blank=True, related_name="procedures")
    keywords = models.TextField(
        blank=True, help_text="Search synonyms separated by commas: باسبور, passport, جواز"
    )
    prerequisites = models.ManyToManyField(
        "self", symmetrical=False, blank=True, related_name="unlocks",
        help_text="Procedures that must be done before this one",
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    last_verified = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    name = bilingual("name")
    summary = bilingual("summary")
    eligibility = bilingual("eligibility")
    where = bilingual("where")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:procedure_detail", args=[self.slug])

    @property
    def keyword_list(self):
        return split_keywords(self.keywords)

    @property
    def is_stale(self):
        return is_stale(self.last_verified, settings.STALE_DAYS)


class Variant(models.Model):
    """A case of a procedure: first time, renewal, lost, damaged, update..."""

    class Code(models.TextChoices):
        FIRST_TIME = "first_time", "First time"
        RENEWAL = "renewal", "Renewal"
        LOST = "lost", "Lost / stolen"
        DAMAGED = "damaged", "Damaged"
        UPDATE = "update", "Change of information"
        FINAL = "final", "Final / permanent"
        OTHER = "other", "Other"

    procedure = models.ForeignKey(Procedure, on_delete=models.CASCADE, related_name="variants")
    code = models.CharField(max_length=20, choices=Code.choices)
    name_ar = models.CharField(max_length=160, blank=True, help_text="Leave empty to use the default label")
    name_en = models.CharField(max_length=160, blank=True)
    conditions_ar = models.TextField(blank=True, help_text="Conditions specific to this case")
    conditions_en = models.TextField(blank=True)
    fee_ar = models.CharField(max_length=250, blank=True, help_text="Only if an official source states it")
    fee_en = models.CharField(max_length=250, blank=True)
    duration_ar = models.CharField(max_length=250, blank=True)
    duration_en = models.CharField(max_length=250, blank=True)
    steps_ar = models.TextField(blank=True, help_text="One step per line")
    steps_en = models.TextField(blank=True)
    notes_ar = models.TextField(blank=True)
    notes_en = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    name = bilingual("name")
    conditions = bilingual("conditions")
    fee = bilingual("fee")
    duration = bilingual("duration")
    notes = bilingual("notes")

    class Meta:
        ordering = ["order", "id"]
        unique_together = [("procedure", "code")]

    def __str__(self):
        return f"{self.procedure.name} / {self.display_name}"

    @property
    def display_name(self):
        return self.name or tr(f"variant_{self.code}")

    @property
    def steps_list(self):
        return [s.strip() for s in pick(self, "steps").splitlines() if s.strip()]


class Question(models.Model):
    procedure = models.ForeignKey(Procedure, on_delete=models.CASCADE, related_name="questions")
    key = models.SlugField(help_text="e.g. age, occupation")
    text_ar = models.CharField(max_length=250)
    text_en = models.CharField(max_length=250, blank=True)
    variants = models.ManyToManyField(
        Variant, blank=True, related_name="questions",
        help_text="Leave empty to ask it for every case",
    )
    order = models.PositiveSmallIntegerField(default=0)

    text = bilingual("text")

    class Meta:
        ordering = ["order", "id"]
        unique_together = [("procedure", "key")]

    def __str__(self):
        return f"{self.procedure.slug}: {self.text}"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    key = models.SlugField(help_text="e.g. adult, minor")
    label_ar = models.CharField(max_length=160)
    label_en = models.CharField(max_length=160, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    label = bilingual("label")

    class Meta:
        ordering = ["order", "id"]
        unique_together = [("question", "key")]

    def __str__(self):
        return f"{self.question.key} = {self.label}"


class Document(models.Model):
    slug = models.SlugField(unique=True)
    name_ar = models.CharField(max_length=200)
    name_en = models.CharField(max_length=200, blank=True)
    description_ar = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    where_ar = models.TextField(blank=True, help_text="Where / how to obtain it")
    where_en = models.TextField(blank=True)
    validity_months = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="How long the document stays valid, if it expires"
    )
    official_url = models.URLField(max_length=500, blank=True)
    sources = models.ManyToManyField(Source, blank=True, related_name="documents")
    keywords = models.TextField(blank=True)
    requires = models.ManyToManyField(
        "self", symmetrical=False, blank=True, related_name="required_by",
        help_text="Documents you need to get before this one",
    )
    last_verified = models.DateField(null=True, blank=True)

    name = bilingual("name")
    description = bilingual("description")
    where = bilingual("where")

    class Meta:
        ordering = ["name_ar"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:document_detail", args=[self.slug])

    @property
    def keyword_list(self):
        return split_keywords(self.keywords)


class Requirement(models.Model):
    """The rule: in this case, this document is required (if the conditions match)."""

    class Priority(models.IntegerChoices):
        OPTIONAL = 1, "Optional"
        RECOMMENDED = 2, "Recommended"
        ESSENTIAL = 3, "Essential"

    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, related_name="requirements")
    document = models.ForeignKey(Document, on_delete=models.PROTECT, related_name="requirements")
    priority = models.PositiveSmallIntegerField(choices=Priority.choices, default=Priority.ESSENTIAL)
    quantity = models.PositiveSmallIntegerField(default=1, help_text="Number of copies / originals")
    note_ar = models.CharField(max_length=300, blank=True)
    note_en = models.CharField(max_length=300, blank=True)
    conditions = models.ManyToManyField(
        Choice, blank=True, related_name="requirements",
        help_text="Show this document only if the user chose one of these answers "
                  "(answers of different questions are combined with AND, "
                  "answers of the same question with OR). Empty = always required.",
    )
    sources = models.ManyToManyField(Source, blank=True, related_name="requirements")
    last_verified = models.DateField(null=True, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    note = bilingual("note")

    class Meta:
        ordering = ["-priority", "order", "id"]
        unique_together = [("variant", "document")]

    def __str__(self):
        return f"{self.variant} -> {self.document}"
