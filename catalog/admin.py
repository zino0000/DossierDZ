from datetime import date

from django.contrib import admin

from .models import Category, Choice, Document, Procedure, Question, Requirement, Source, Variant


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("__str__", "kind", "url", "last_verified")
    list_filter = ("kind",)
    search_fields = ("title_ar", "title_en", "url")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("icon", "name_ar", "name_en", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name_en",)}


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 0
    fields = ("code", "name_ar", "name_en", "fee_ar", "order", "is_active")
    show_change_link = True


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0
    fields = ("key", "text_ar", "text_en", "order")
    show_change_link = True


@admin.action(description="Mark as verified today")
def mark_verified(modeladmin, request, queryset):
    queryset.update(status=Procedure.Status.VERIFIED, last_verified=date.today())


@admin.register(Procedure)
class ProcedureAdmin(admin.ModelAdmin):
    list_display = ("name_ar", "name_en", "category", "status", "last_verified", "needs_review", "is_active")
    list_filter = ("category", "status", "is_active")
    search_fields = ("name_ar", "name_en", "keywords", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    filter_horizontal = ("sources", "prerequisites")
    inlines = [VariantInline, QuestionInline]
    actions = [mark_verified]
    fieldsets = (
        (None, {"fields": ("category", "slug", ("name_ar", "name_en"), "keywords", "is_active", "order")}),
        ("Content", {"fields": (("summary_ar", "summary_en"), ("eligibility_ar", "eligibility_en"),
                                ("where_ar", "where_en"), "official_url")}),
        ("Sources & verification", {"fields": ("sources", "status", "last_verified")}),
        ("Order of procedures", {"fields": ("prerequisites",)}),
    )

    @admin.display(boolean=True, description="Needs review")
    def needs_review(self, obj):
        return obj.is_stale or obj.status == Procedure.Status.DRAFT


class RequirementInline(admin.TabularInline):
    model = Requirement
    extra = 0
    autocomplete_fields = ["document"]
    fields = ("document", "priority", "quantity", "note_ar", "note_en", "conditions", "sources", "last_verified")

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "conditions":
            qs = Choice.objects.select_related("question")
            match = getattr(request, "resolver_match", None)
            object_id = match.kwargs.get("object_id") if match else None
            if object_id:
                variant = Variant.objects.filter(pk=object_id).first()
                if variant:
                    qs = qs.filter(question__procedure_id=variant.procedure_id)
            kwargs["queryset"] = qs
        return super().formfield_for_manytomany(db_field, request, **kwargs)


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ("__str__", "code", "fee_ar", "is_active")
    list_filter = ("procedure", "code", "is_active")
    search_fields = ("procedure__name_ar", "procedure__name_en", "name_ar")
    filter_horizontal = ()
    inlines = [RequirementInline]


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2
    fields = ("key", "label_ar", "label_en", "order")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text_ar", "procedure", "key", "order")
    list_filter = ("procedure",)
    filter_horizontal = ("variants",)
    inlines = [ChoiceInline]

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "variants":
            match = getattr(request, "resolver_match", None)
            object_id = match.kwargs.get("object_id") if match else None
            if object_id:
                q = Question.objects.filter(pk=object_id).first()
                if q:
                    kwargs["queryset"] = Variant.objects.filter(procedure_id=q.procedure_id)
        return super().formfield_for_manytomany(db_field, request, **kwargs)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("name_ar", "name_en", "validity_months", "last_verified")
    search_fields = ("name_ar", "name_en", "keywords", "slug")
    prepopulated_fields = {"slug": ("name_en",)}
    filter_horizontal = ("sources", "requires")


@admin.register(Requirement)
class RequirementAdmin(admin.ModelAdmin):
    list_display = ("variant", "document", "priority", "quantity", "has_conditions", "has_official_source")
    list_filter = ("priority", "variant__procedure", "variant__code")
    search_fields = ("document__name_ar", "document__name_en", "variant__procedure__name_ar")
    autocomplete_fields = ("document",)
    filter_horizontal = ("conditions", "sources")

    @admin.display(boolean=True)
    def has_conditions(self, obj):
        return obj.conditions.exists()

    @admin.display(boolean=True)
    def has_official_source(self, obj):
        return obj.sources.filter(kind=Source.Kind.OFFICIAL).exists()
