from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, F, Q, Sum, Value
from django.db.models.functions import Coalesce, TruncDay, TruncMonth, TruncYear
from django.urls import path
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments.models import Appointment
from apps.billing.models import Bill
from apps.common.permissions import IsAdmin
from apps.doctors.models import Doctor
from apps.patients.models import Patient


def _shift_months(dt, delta_months: int):
    year = dt.year + (dt.month - 1 + delta_months) // 12
    month = (dt.month - 1 + delta_months) % 12 + 1
    return dt.replace(year=year, month=month, day=1, hour=0, minute=0, second=0, microsecond=0)


class DashboardStatsResponseSerializer(serializers.Serializer):
    total_patients = serializers.IntegerField()
    total_doctors = serializers.IntegerField()
    total_appointments = serializers.IntegerField()
    appointments_today = serializers.IntegerField()
    pending_appointments = serializers.IntegerField()
    completed_appointments = serializers.IntegerField()
    total_revenue = serializers.FloatField()
    revenue_this_month = serializers.FloatField()
    new_patients_this_month = serializers.IntegerField()
    appointments_by_status = serializers.ListField(child=serializers.DictField())
    top_doctors = serializers.ListField(child=serializers.DictField())


class RevenueReportResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    total_revenue = serializers.FloatField()
    paid_count = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    data = serializers.ListField(child=serializers.DictField())


class AppointmentsSummaryResponseSerializer(serializers.Serializer):
    by_status = serializers.ListField(child=serializers.DictField())
    by_month = serializers.ListField(child=serializers.DictField())
    by_specialization = serializers.ListField(child=serializers.DictField())


class DashboardStatsView(APIView):
    """Admin KPI dashboard using SQL-level ORM aggregations."""

    permission_classes = [IsAdmin]

    @extend_schema(responses={200: DashboardStatsResponseSerializer}, tags=["analytics"])
    def get(self, request):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        total_patients = Patient.objects.count()
        new_patients_this_month = Patient.objects.filter(created_at__gte=month_start).count()
        total_doctors = Doctor.objects.count()

        appt_agg = Appointment.objects.aggregate(
            total=Count("id"),
            today=Count("id", filter=Q(appointment_date__gte=today_start, appointment_date__lt=today_end)),
            pending=Count("id", filter=Q(status=Appointment.Status.PENDING)),
            completed=Count("id", filter=Q(status=Appointment.Status.COMPLETED)),
        )

        revenue_agg = Bill.objects.filter(status=Bill.Status.PAID).aggregate(
            total=Coalesce(Sum("amount"), Value(Decimal("0.00"))),
            this_month=Coalesce(
                Sum("amount", filter=Q(created_at__gte=month_start)),
                Value(Decimal("0.00")),
            ),
        )

        status_rows = list(
            Appointment.objects.values("status").annotate(count=Count("id")).order_by("status")
        )

        top_doctor_rows = (
            Doctor.objects.select_related("user")
            .annotate(appointment_count=Count("appointments"))
            .filter(appointment_count__gt=0)
            .order_by("-appointment_count", "id")[:5]
        )

        top_doctors = [
            {
                "doctor_id": doc.id,
                "name": doc.user.get_full_name().strip() or doc.user.username,
                "specialization": doc.specialization,
                "appointment_count": doc.appointment_count,
            }
            for doc in top_doctor_rows
        ]

        return Response(
            {
                "total_patients": total_patients,
                "total_doctors": total_doctors,
                "total_appointments": appt_agg["total"],
                "appointments_today": appt_agg["today"],
                "pending_appointments": appt_agg["pending"],
                "completed_appointments": appt_agg["completed"],
                "total_revenue": float(revenue_agg["total"]),
                "revenue_this_month": float(revenue_agg["this_month"]),
                "new_patients_this_month": new_patients_this_month,
                "appointments_by_status": status_rows,
                "top_doctors": top_doctors,
            }
        )


class RevenueReportView(APIView):
    """Revenue aggregation by week, month, or year using TruncDay/TruncMonth/TruncYear."""

    permission_classes = [IsAdmin]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="period",
                type=OpenApiTypes.STR,
                enum=["week", "month", "year"],
                required=False,
            )
        ],
        responses={200: RevenueReportResponseSerializer},
        tags=["analytics"],
    )
    def get(self, request):
        period = request.query_params.get("period", "month")
        if period not in ("week", "month", "year"):
            period = "month"

        bill_summary = Bill.objects.aggregate(
            total_revenue=Coalesce(
                Sum("amount", filter=Q(status=Bill.Status.PAID)),
                Value(Decimal("0.00")),
            ),
            paid_count=Count("id", filter=Q(status=Bill.Status.PAID)),
            pending_count=Count("id", filter=Q(status=Bill.Status.PENDING)),
        )

        now = timezone.now()
        paid_qs = Bill.objects.filter(status=Bill.Status.PAID)
        buckets = []

        if period == "week":
            start = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
            grouped = (
                paid_qs.filter(created_at__gte=start)
                .annotate(bucket=TruncDay("created_at"))
                .values("bucket")
                .annotate(revenue=Coalesce(Sum("amount"), Value(Decimal("0.00"))), count=Count("id"))
            )
            by_key = {row["bucket"].date(): row for row in grouped if row["bucket"]}
            for i in range(6, -1, -1):
                day = (now - timedelta(days=i)).date()
                row = by_key.get(day)
                buckets.append(
                    {
                        "label": day.strftime("%a"),
                        "revenue": float(row["revenue"]) if row else 0.0,
                        "count": row["count"] if row else 0,
                    }
                )
        elif period == "month":
            start = _shift_months(now, -11)
            grouped = (
                paid_qs.filter(created_at__gte=start)
                .annotate(bucket=TruncMonth("created_at"))
                .values("bucket")
                .annotate(revenue=Coalesce(Sum("amount"), Value(Decimal("0.00"))), count=Count("id"))
            )
            by_key = {(row["bucket"].year, row["bucket"].month): row for row in grouped if row["bucket"]}
            for i in range(-11, 1):
                dt = _shift_months(now, i)
                row = by_key.get((dt.year, dt.month))
                buckets.append(
                    {
                        "label": dt.strftime("%b"),
                        "revenue": float(row["revenue"]) if row else 0.0,
                        "count": row["count"] if row else 0,
                    }
                )
        else:
            start_year = now.year - 4
            start = now.replace(year=start_year, month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            grouped = (
                paid_qs.filter(created_at__gte=start)
                .annotate(bucket=TruncYear("created_at"))
                .values("bucket")
                .annotate(revenue=Coalesce(Sum("amount"), Value(Decimal("0.00"))), count=Count("id"))
            )
            by_key = {row["bucket"].year: row for row in grouped if row["bucket"]}
            for year in range(start_year, now.year + 1):
                row = by_key.get(year)
                buckets.append(
                    {
                        "label": str(year),
                        "revenue": float(row["revenue"]) if row else 0.0,
                        "count": row["count"] if row else 0,
                    }
                )

        return Response(
            {
                "period": period,
                "total_revenue": float(bill_summary["total_revenue"]),
                "paid_count": bill_summary["paid_count"],
                "pending_count": bill_summary["pending_count"],
                "data": buckets,
            }
        )


class AppointmentsSummaryView(APIView):
    """Appointments breakdown by status, month, and doctor specialization."""

    permission_classes = [IsAdmin]

    @extend_schema(responses={200: AppointmentsSummaryResponseSerializer}, tags=["analytics"])
    def get(self, request):
        by_status = list(
            Appointment.objects.values("status").annotate(count=Count("id")).order_by("status")
        )

        now = timezone.now()
        start = _shift_months(now, -11)
        monthly_rows = (
            Appointment.objects.filter(appointment_date__gte=start)
            .annotate(bucket=TruncMonth("appointment_date"))
            .values("bucket")
            .annotate(count=Count("id"))
        )
        by_month_map = {
            (row["bucket"].year, row["bucket"].month): row["count"]
            for row in monthly_rows
            if row["bucket"]
        }
        by_month = []
        for i in range(-11, 1):
            dt = _shift_months(now, i)
            by_month.append(
                {
                    "month": dt.strftime("%b %y"),
                    "count": by_month_map.get((dt.year, dt.month), 0),
                }
            )

        by_specialization = list(
            Appointment.objects.values(specialization=F("doctor__specialization"))
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        return Response(
            {
                "by_status": by_status,
                "by_month": by_month,
                "by_specialization": by_specialization,
            }
        )


urlpatterns = [
    path("analytics/dashboard", DashboardStatsView.as_view(), name="analytics-dashboard"),
    path("analytics/revenue", RevenueReportView.as_view(), name="analytics-revenue"),
    path(
        "analytics/appointments-summary",
        AppointmentsSummaryView.as_view(),
        name="analytics-appointments-summary",
    ),
]
