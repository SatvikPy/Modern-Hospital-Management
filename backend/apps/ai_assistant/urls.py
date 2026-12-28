from django.urls import path

from .views import (
    AnalyzeReportView,
    ChatbotView,
    PredictDiseaseView,
    RecommendDoctorView,
)

urlpatterns = [
    path("ai/predict-disease", PredictDiseaseView.as_view(), name="ai-predict-disease"),
    path("ai/recommend-doctor", RecommendDoctorView.as_view(), name="ai-recommend-doctor"),
    path("ai/analyze-report", AnalyzeReportView.as_view(), name="ai-analyze-report"),
    path("ai/chatbot", ChatbotView.as_view(), name="ai-chatbot"),
]
