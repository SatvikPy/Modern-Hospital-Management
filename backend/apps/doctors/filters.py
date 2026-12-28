import django_filters
from django.db.models import Q

from .models import Doctor


class DoctorFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    specialization = django_filters.CharFilter(field_name="specialization", lookup_expr="icontains")

    class Meta:
        model = Doctor
        fields = ["specialization"]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(user__username__icontains=value)
            | Q(user__first_name__icontains=value)
            | Q(user__last_name__icontains=value)
            | Q(specialization__icontains=value)
        )
