from django.db import transaction
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.accounts.models import User
from apps.common.permissions import IsAppointmentParticipantOrAdmin
from .filters import AppointmentFilter
from .models import Appointment
from .serializers import (
    AppointmentCreateSerializer,
    AppointmentSerializer,
    AppointmentUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=["appointments"]),
    retrieve=extend_schema(tags=["appointments"]),
    create=extend_schema(request=AppointmentCreateSerializer, responses={201: AppointmentSerializer}, tags=["appointments"]),
    partial_update=extend_schema(request=AppointmentUpdateSerializer, responses={200: AppointmentSerializer}, tags=["appointments"]),
    destroy=extend_schema(tags=["appointments"]),
)
class AppointmentViewSet(viewsets.ModelViewSet):
    """Appointment booking and workflow management with ORM joins and RBAC."""

    queryset = Appointment.objects.select_related("patient__user", "doctor__user").all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAppointmentParticipantOrAdmin]
    filterset_class = AppointmentFilter
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return qs
        if user.role == User.Role.DOCTOR:
            return qs.filter(doctor__user=user)
        return qs.filter(patient__user=user)

    def get_serializer_class(self):
        if self.action == "create":
            return AppointmentCreateSerializer
        if self.action in ("partial_update", "update"):
            return AppointmentUpdateSerializer
        return AppointmentSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        patient = serializer.validated_data["patient"]
        if request.user.role == User.Role.PATIENT and patient.user_id != request.user.id:
            raise PermissionDenied("Patients can only book appointments for themselves.")

        appointment = Appointment.objects.create(
            **serializer.validated_data,
            status=Appointment.Status.PENDING,
        )
        appointment = Appointment.objects.select_related(
            "patient__user", "doctor__user"
        ).get(pk=appointment.pk)
        return Response(
            AppointmentSerializer(appointment).data,
            status=status.HTTP_201_CREATED,
        )

    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data.get("status")
        if request.user.role == User.Role.PATIENT and new_status is not None:
            if new_status != Appointment.Status.CANCELLED:
                raise PermissionDenied("Patients can only cancel their appointments.")

        serializer.save()
        instance = Appointment.objects.select_related(
            "patient__user", "doctor__user"
        ).get(pk=instance.pk)
        return Response(AppointmentSerializer(instance).data, status=status.HTTP_200_OK)
