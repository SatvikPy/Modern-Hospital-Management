import django_filters

from .models import Appointment


class AppointmentFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status", lookup_expr="iexact")
    patient_id = django_filters.NumberFilter(field_name="patient_id")
    doctor_id = django_filters.NumberFilter(field_name="doctor_id")
    date = django_filters.DateFilter(field_name="appointment_date", lookup_expr="date")

    class Meta:
        model = Appointment
        fields = ["status", "patient_id", "doctor_id", "date"]
