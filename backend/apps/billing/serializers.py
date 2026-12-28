from rest_framework import serializers

from apps.appointments.models import Appointment
from apps.patients.models import Patient
from apps.patients.serializers import PatientSerializer
from .models import Bill


class BillSerializer(serializers.ModelSerializer):
    patient_id = serializers.IntegerField(source="patient.id", read_only=True)
    appointment_id = serializers.IntegerField(
        source="appointment.id", allow_null=True, read_only=True
    )
    amount = serializers.FloatField()
    patient = PatientSerializer(read_only=True)

    class Meta:
        model = Bill
        fields = [
            "id",
            "patient_id",
            "appointment_id",
            "amount",
            "status",
            "description",
            "due_date",
            "paid_at",
            "patient",
            "created_at",
        ]
        read_only_fields = ["id", "patient_id", "appointment_id", "patient", "created_at"]


class BillCreateSerializer(serializers.ModelSerializer):
    patient_id = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.select_related("user").all(),
        source="patient",
    )
    appointment_id = serializers.PrimaryKeyRelatedField(
        queryset=Appointment.objects.all(),
        source="appointment",
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Bill
        fields = [
            "patient_id",
            "appointment_id",
            "amount",
            "description",
            "due_date",
        ]


class BillUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bill
        fields = [
            "status",
            "amount",
            "description",
            "paid_at",
        ]
