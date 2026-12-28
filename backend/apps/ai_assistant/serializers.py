from rest_framework import serializers

from apps.doctors.serializers import DoctorSerializer


class DiseasePredictionInputSerializer(serializers.Serializer):
    symptoms = serializers.ListField(
        child=serializers.CharField(),
        min_length=1,
    )


class DiseasePredictionResultSerializer(serializers.Serializer):
    disease = serializers.CharField()
    confidence = serializers.FloatField()
    description = serializers.CharField()
    precautions = serializers.ListField(child=serializers.CharField())
    recommended_specialist = serializers.CharField()


class DoctorRecommendationInputSerializer(serializers.Serializer):
    disease = serializers.CharField()


class DoctorRecommendationResultSerializer(serializers.Serializer):
    specialist = serializers.CharField()
    reasoning = serializers.CharField()
    matching_doctors = DoctorSerializer(many=True)


class ReportAnalysisInputSerializer(serializers.Serializer):
    report_text = serializers.CharField()
    report_type = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class AbnormalValueSerializer(serializers.Serializer):
    parameter = serializers.CharField()
    value = serializers.CharField()
    normal_range = serializers.CharField()
    status = serializers.ChoiceField(choices=["high", "low", "normal"])


class ReportAnalysisResultSerializer(serializers.Serializer):
    summary = serializers.CharField()
    abnormal_values = AbnormalValueSerializer(many=True)
    recommendations = serializers.ListField(child=serializers.CharField())
    urgency_level = serializers.ChoiceField(choices=["low", "medium", "high"])


class ChatMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=["user", "assistant"])
    content = serializers.CharField()


class ChatbotInputSerializer(serializers.Serializer):
    message = serializers.CharField()
    conversation_history = ChatMessageSerializer(many=True, required=False, default=list)


class ChatbotResponseSerializer(serializers.Serializer):
    response = serializers.CharField()
    sources = serializers.ListField(child=serializers.CharField())
