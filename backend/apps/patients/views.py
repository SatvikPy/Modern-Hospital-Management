from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import User
from apps.common.permissions import IsAdmin, IsPatientOwnerOrStaff
from .filters import PatientFilter
from .models import Patient
from .serializers import PatientSerializer, PatientWriteSerializer


@extend_schema_view(
    list=extend_schema(tags=["patients"]),
    retrieve=extend_schema(tags=["patients"]),
    create=extend_schema(request=PatientWriteSerializer, responses={201: PatientSerializer}, tags=["patients"]),
    partial_update=extend_schema(request=PatientWriteSerializer, responses={200: PatientSerializer}, tags=["patients"]),
    destroy=extend_schema(tags=["patients"]),
)
class PatientViewSet(viewsets.ModelViewSet):
    """CRUD viewset for patient profiles with select_related & RBAC scoping."""

    queryset = Patient.objects.select_related("user").all()
    serializer_class = PatientSerializer
    filterset_class = PatientFilter
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdmin()]
        return [IsAuthenticated(), IsPatientOwnerOrStaff()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in (User.Role.ADMIN, User.Role.DOCTOR):
            return qs
        return qs.filter(user=user)

    def get_serializer_class(self):
        if self.action in ("create", "partial_update", "update"):
            return PatientWriteSerializer
        return PatientSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_user = serializer.validated_data.get("user", request.user)
        if request.user.role != User.Role.ADMIN and target_user.id != request.user.id:
            raise PermissionDenied("Patients can only create their own profile.")

        patient = Patient.objects.create(
            user=target_user,
            **{k: v for k, v in serializer.validated_data.items() if k != "user"},
        )
        patient = Patient.objects.select_related("user").get(pk=patient.pk)
        return Response(PatientSerializer(patient).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance.refresh_from_db()
        return Response(PatientSerializer(instance).data, status=status.HTTP_200_OK)
