from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.accounts.models import User
from apps.common.permissions import (
    IsMedicalReportAccessible,
    IsPrescriptionParticipantOrAdmin,
)
from .filters import MedicalReportFilter, PrescriptionFilter
from .models import MedicalReport, Prescription
from .serializers import (
    MedicalReportCreateSerializer,
    MedicalReportSerializer,
    PrescriptionCreateSerializer,
    PrescriptionSerializer,
    PrescriptionUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=["prescriptions"]),
    retrieve=extend_schema(tags=["prescriptions"]),
    create=extend_schema(request=PrescriptionCreateSerializer, responses={201: PrescriptionSerializer}, tags=["prescriptions"]),
    partial_update=extend_schema(request=PrescriptionUpdateSerializer, responses={200: PrescriptionSerializer}, tags=["prescriptions"]),
)
class PrescriptionViewSet(viewsets.ModelViewSet):
    """Doctor-issued prescriptions scoped to participants and admins."""

    queryset = Prescription.objects.select_related(
        "appointment__patient__user",
        "appointment__doctor__user",
    ).all()
    serializer_class = PrescriptionSerializer
    permission_classes = [IsPrescriptionParticipantOrAdmin]
    filterset_class = PrescriptionFilter
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return qs
        if user.role == User.Role.DOCTOR:
            return qs.filter(appointment__doctor__user=user)
        return qs.filter(appointment__patient__user=user)

    def get_serializer_class(self):
        if self.action == "create":
            return PrescriptionCreateSerializer
        if self.action in ("partial_update", "update"):
            return PrescriptionUpdateSerializer
        return PrescriptionSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        appointment = serializer.validated_data["appointment"]
        if (
            request.user.role == User.Role.DOCTOR
            and appointment.doctor.user_id != request.user.id
        ):
            raise PermissionDenied("Doctors can only prescribe for their own appointments.")

        prescription = serializer.save()
        prescription = Prescription.objects.select_related(
            "appointment__patient__user",
            "appointment__doctor__user",
        ).get(pk=prescription.pk)
        return Response(
            PrescriptionSerializer(prescription).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance = Prescription.objects.select_related(
            "appointment__patient__user",
            "appointment__doctor__user",
        ).get(pk=instance.pk)
        return Response(PrescriptionSerializer(instance).data, status=status.HTTP_200_OK)


@extend_schema_view(
    list=extend_schema(tags=["medical-reports"]),
    retrieve=extend_schema(tags=["medical-reports"]),
    create=extend_schema(request=MedicalReportCreateSerializer, responses={201: MedicalReportSerializer}, tags=["medical-reports"]),
    destroy=extend_schema(tags=["medical-reports"]),
)
class MedicalReportViewSet(viewsets.ModelViewSet):
    """Patient medical reports with doctor-patient relation scoping."""

    queryset = MedicalReport.objects.select_related("patient__user").all()
    serializer_class = MedicalReportSerializer
    permission_classes = [IsMedicalReportAccessible]
    filterset_class = MedicalReportFilter
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return qs
        if user.role == User.Role.PATIENT:
            return qs.filter(patient__user=user)
        return qs.filter(patient__appointments__doctor__user=user).distinct()

    def get_serializer_class(self):
        if self.action == "create":
            return MedicalReportCreateSerializer
        return MedicalReportSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        patient = serializer.validated_data["patient"]
        if request.user.role == User.Role.PATIENT and patient.user_id != request.user.id:
            raise PermissionDenied("Patients can only upload their own medical reports.")

        report = serializer.save()
        report = MedicalReport.objects.select_related("patient__user").get(pk=report.pk)
        return Response(
            MedicalReportSerializer(report).data,
            status=status.HTTP_201_CREATED,
        )
