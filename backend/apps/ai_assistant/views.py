from django.urls import path
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.doctors.serializers import DoctorSerializer
from .ml.predictor import predict_disease_from_symptoms
from .serializers import (
    ChatbotInputSerializer,
    ChatbotResponseSerializer,
    DiseasePredictionInputSerializer,
    DiseasePredictionResultSerializer,
    DoctorRecommendationInputSerializer,
    DoctorRecommendationResultSerializer,
    ReportAnalysisInputSerializer,
    ReportAnalysisResultSerializer,
)
from .services import (
    analyze_medical_report_text,
    generate_chatbot_reply,
    recommend_doctor_for_disease,
)


class PredictDiseaseView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=DiseasePredictionInputSerializer,
        responses={200: DiseasePredictionResultSerializer},
        tags=["ai"],
    )
    def post(self, request):
        serializer = DiseasePredictionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = predict_disease_from_symptoms(serializer.validated_data["symptoms"])
        return Response(result, status=status.HTTP_200_OK)


class RecommendDoctorView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=DoctorRecommendationInputSerializer,
        responses={200: DoctorRecommendationResultSerializer},
        tags=["ai"],
    )
    def post(self, request):
        serializer = DoctorRecommendationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        specialist, reasoning, doctors = recommend_doctor_for_disease(
            serializer.validated_data["disease"]
        )
        return Response(
            {
                "specialist": specialist,
                "reasoning": reasoning,
                "matching_doctors": DoctorSerializer(doctors, many=True).data,
            },
            status=status.HTTP_200_OK,
        )


class AnalyzeReportView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ReportAnalysisInputSerializer,
        responses={200: ReportAnalysisResultSerializer},
        tags=["ai"],
    )
    def post(self, request):
        serializer = ReportAnalysisInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = analyze_medical_report_text(
            report_text=serializer.validated_data["report_text"],
            report_type=serializer.validated_data.get("report_type"),
        )
        return Response(result, status=status.HTTP_200_OK)


class ChatbotView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ChatbotInputSerializer,
        responses={200: ChatbotResponseSerializer},
        tags=["ai"],
    )
    def post(self, request):
        serializer = ChatbotInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = generate_chatbot_reply(
            message=serializer.validated_data["message"],
            conversation_history=serializer.validated_data.get("conversation_history", []),
        )
        return Response(result, status=status.HTTP_200_OK)
