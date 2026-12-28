import django_filters

from .models import MedicalReport, Prescription


class PrescriptionFilter(django_filters.FilterSet):
    appointment_id = django_filters.NumberFilter(field_name="appointment_id")
    patient_id = django_filters.NumberFilter(field_name="appointment__patient_id")

    class Meta:
        model = Prescription
        fields = ["appointment_id", "patient_id"]


class MedicalReportFilter(django_filters.FilterSet):
    patient_id = django_filters.NumberFilter(field_name="patient_id")

    class Meta:
        model = MedicalReport
        fields = ["patient_id"]
