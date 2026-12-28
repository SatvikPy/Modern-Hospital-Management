import json

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.appointments.models import Appointment
from apps.appointments.serializers import AppointmentSerializer
from apps.patients.models import Patient
from apps.patients.serializers import PatientSerializer
from .models import MedicalReport, Prescription


@extend_schema_field(OpenApiTypes.ANY)
class FlexibleMedicinesField(serializers.Field):
    """Accept comma-separated string or list of medicines and serialize as list[str]."""

    def to_representation(self, value):
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                try:
                    parsed = json.loads(stripped)
                    if isinstance(parsed, list):
                        return [str(item) for item in parsed]
                except json.JSONDecodeError:
                    pass
            return [m.strip() for m in stripped.split(",") if m.strip()]
        return [str(value)]

    def to_internal_value(self, data):
        if isinstance(data, list):
            cleaned = [str(item).strip() for item in data if str(item).strip()]
            if not cleaned:
                raise serializers.ValidationError("At least one medicine is required.")
            return cleaned
        if isinstance(data, str):
            cleaned = [m.strip() for m in data.split(",") if m.strip()]
            if not cleaned:
                raise serializers.ValidationError("At least one medicine is required.")
            return cleaned
        raise serializers.ValidationError("medicines must be a list or comma-separated string.")


@extend_schema_field(OpenApiTypes.ANY)
class FlexibleJSONField(serializers.Field):
    """Accept JSON string or structured list/dict for abnormalValues."""

    def to_representation(self, value):
        if value is None:
            return None
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value

    def to_internal_value(self, data):
        if data is None or data == "":
            return None
        if isinstance(data, str):
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return data
        return data


class PrescriptionSerializer(serializers.ModelSerializer):
    appointment_id = serializers.IntegerField(source="appointment.id", read_only=True)
    appointment = AppointmentSerializer(read_only=True)
    medicines = FlexibleMedicinesField()

    class Meta:
        model = Prescription
        fields = [
            "id",
            "appointment_id",
            "medicines",
            "instructions",
            "diagnosis",
            "appointment",
            "created_at",
        ]
        read_only_fields = ["id", "appointment_id", "appointment", "created_at"]


class PrescriptionCreateSerializer(serializers.ModelSerializer):
    appointment_id = serializers.PrimaryKeyRelatedField(
        queryset=Appointment.objects.select_related("patient__user", "doctor__user").all(),
        source="appointment",
    )
    medicines = FlexibleMedicinesField()

    class Meta:
        model = Prescription
        fields = ["appointment_id", "medicines", "instructions", "diagnosis"]


class PrescriptionUpdateSerializer(serializers.ModelSerializer):
    medicines = FlexibleMedicinesField(required=False)

    class Meta:
        model = Prescription
        fields = ["medicines", "instructions", "diagnosis"]


class MedicalReportSerializer(serializers.ModelSerializer):
    patient_id = serializers.IntegerField(source="patient.id", read_only=True)
    patient = PatientSerializer(read_only=True)
    abnormal_values = FlexibleJSONField(required=False, allow_null=True)

    class Meta:
        model = MedicalReport
        fields = [
            "id",
            "patient_id",
            "report_type",
            "report_file",
            "summary",
            "abnormal_values",
            "uploaded_at",
            "patient",
        ]
        read_only_fields = ["id", "patient_id", "uploaded_at", "patient"]


class MedicalReportCreateSerializer(serializers.ModelSerializer):
    patient_id = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.select_related("user").all(),
        source="patient",
    )
    abnormal_values = FlexibleJSONField(required=False, allow_null=True)

    class Meta:
        model = MedicalReport
        fields = [
            "patient_id",
            "report_type",
            "report_file",
            "summary",
            "abnormal_values",
        ]
