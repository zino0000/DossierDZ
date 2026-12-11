from rest_framework import serializers

from catalog.models import Choice, Document, Procedure, Question, Requirement, Source, Variant


class SourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Source
        fields = ["title_ar", "title_en", "url", "kind", "last_verified"]


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ["slug", "name_ar", "name_en", "description_ar", "description_en",
                  "where_ar", "where_en", "validity_months", "official_url", "last_verified"]


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id", "key", "label_ar", "label_en"]


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)
    variants = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "key", "text_ar", "text_en", "variants", "choices"]


class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = ["id", "code", "name_ar", "name_en", "fee_ar", "fee_en", "duration_ar",
                  "duration_en", "steps_ar", "steps_en"]


class ProcedureListSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)

    class Meta:
        model = Procedure
        fields = ["slug", "name_ar", "name_en", "category", "status", "last_verified"]


class ProcedureDetailSerializer(ProcedureListSerializer):
    variants = VariantSerializer(many=True, read_only=True)
    questions = QuestionSerializer(many=True, read_only=True)
    sources = SourceSerializer(many=True, read_only=True)

    class Meta(ProcedureListSerializer.Meta):
        fields = ProcedureListSerializer.Meta.fields + [
            "summary_ar", "summary_en", "eligibility_ar", "eligibility_en",
            "where_ar", "where_en", "official_url", "variants", "questions", "sources",
        ]


class ResolveInputSerializer(serializers.Serializer):
    variant = serializers.IntegerField()
    answers = serializers.DictField(child=serializers.IntegerField(), required=False, default=dict)

    def validate_answers(self, value):
        if not all(str(k).isdigit() for k in value):
            raise serializers.ValidationError("Keys must be question ids (integers).")
        return value


class RequirementOutSerializer(serializers.ModelSerializer):
    document = DocumentSerializer(read_only=True)

    class Meta:
        model = Requirement
        fields = ["document", "priority", "quantity", "note_ar", "note_en"]
