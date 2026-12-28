from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.common.permissions import IsAdmin, IsDoctorOwnerOrAdmin
from .filters import DoctorFilter
from .models import Doctor
from .serializers import DoctorSerializer, DoctorUpdateSerializer, DoctorWriteSerializer


@extend_schema_view(
    list=extend_schema(tags=["doctors"]),
    retrieve=extend_schema(tags=["doctors"]),
    create=extend_schema(request=DoctorWriteSerializer, responses={201: DoctorSerializer}, tags=["doctors"]),
    partial_update=extend_schema(request=DoctorUpdateSerializer, responses={200: DoctorSerializer}, tags=["doctors"]),
    destroy=extend_schema(tags=["doctors"]),
)
class DoctorViewSet(viewsets.ModelViewSet):
    """Publicly readable doctor directory; admin-managed creation/deletion."""

    queryset = Doctor.objects.select_related("user").all()
    serializer_class = DoctorSerializer
    filterset_class = DoctorFilter
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "partial_update":
            return [IsDoctorOwnerOrAdmin()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.action == "create":
            return DoctorWriteSerializer
        if self.action in ("partial_update", "update"):
            return DoctorUpdateSerializer
        return DoctorSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        doctor = serializer.save()
        doctor = Doctor.objects.select_related("user").get(pk=doctor.pk)
        return Response(DoctorSerializer(doctor).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        instance.refresh_from_db()
        return Response(DoctorSerializer(instance).data, status=status.HTTP_200_OK)
