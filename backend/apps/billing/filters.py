import django_filters

from .models import Bill


class BillFilter(django_filters.FilterSet):
    patient_id = django_filters.NumberFilter(field_name="patient_id")
    status = django_filters.CharFilter(field_name="status", lookup_expr="iexact")

    class Meta:
        model = Bill
        fields = ["patient_id", "status"]
