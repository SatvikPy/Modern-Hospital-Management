from rest_framework import serializers

from apps.doctors.models import Doctor
from apps.doctors.serializers import DoctorSerializer
from apps.patients.models import Patient
from apps.patients.serializers import PatientSerializer
from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    patient_id = serializers.IntegerField(source="patient.id", read_only=True)
    doctor_id = serializers.IntegerField(source="doctor.id", read_only=True)
    patient = PatientSerializer(read_only=True)
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient_id",
            "doctor_id",
            "appointment_date",
            "status",
            "notes",
            "reason",
            "patient",
            "doctor",
            "created_at",
        ]
        read_only_fields = ["id", "patient_id", "doctor_id", "patient", "doctor", "created_at"]


class AppointmentCreateSerializer(serializers.ModelSerializer):
    patient_id = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.select_related("user").all(),
        source="patient",
    )
    doctor_id = serializers.PrimaryKeyRelatedField(
        queryset=Doctor.objects.select_related("user").all(),
        source="doctor",
    )

    class Meta:
        model = Appointment
        fields = [
            "patient_id",
            "doctor_id",
            "appointment_date",
            "notes",
            "reason",
        ]


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "appointment_date",
            "status",
            "notes",
            "reason",
        ]
