import django_filters
from django.db.models import Q

from .models import Patient


class PatientFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    blood_group = django_filters.CharFilter(field_name="blood_group", lookup_expr="iexact")

    class Meta:
        model = Patient
        fields = ["blood_group"]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(user__username__icontains=value)
            | Q(user__email__icontains=value)
            | Q(user__first_name__icontains=value)
            | Q(user__last_name__icontains=value)
        )
