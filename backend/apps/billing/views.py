from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.accounts.models import User
from apps.common.permissions import IsBillOwnerOrAdmin
from .filters import BillFilter
from .models import Bill
from .serializers import BillCreateSerializer, BillSerializer, BillUpdateSerializer


@extend_schema_view(
    list=extend_schema(tags=["billing"]),
    retrieve=extend_schema(tags=["billing"]),
    create=extend_schema(request=BillCreateSerializer, responses={201: BillSerializer}, tags=["billing"]),
    partial_update=extend_schema(request=BillUpdateSerializer, responses={200: BillSerializer}, tags=["billing"]),
)
class BillViewSet(viewsets.ModelViewSet):
    """Patient billing endpoints; admin creates/updates, patients view own bills."""

    queryset = Bill.objects.select_related("patient__user", "appointment").all()
    serializer_class = BillSerializer
    permission_classes = [IsBillOwnerOrAdmin]
    filterset_class = BillFilter
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == User.Role.ADMIN:
            return qs
        return qs.filter(patient__user=user)

    def get_serializer_class(self):
        if self.action == "create":
            return BillCreateSerializer
        if self.action in ("partial_update", "update"):
            return BillUpdateSerializer
        return BillSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bill = Bill.objects.create(
            **serializer.validated_data,
            status=Bill.Status.PENDING,
        )
        bill = Bill.objects.select_related("patient__user", "appointment").get(pk=bill.pk)
        return Response(BillSerializer(bill).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        validated = dict(serializer.validated_data)
        if (
            validated.get("status") == Bill.Status.PAID
            and not validated.get("paid_at")
            and not instance.paid_at
        ):
            validated["paid_at"] = timezone.now().isoformat()

        for attr, value in validated.items():
            setattr(instance, attr, value)
        instance.save()

        instance = Bill.objects.select_related("patient__user", "appointment").get(pk=instance.pk)
        return Response(BillSerializer(instance).data, status=status.HTTP_200_OK)
