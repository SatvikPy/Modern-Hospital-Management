from django.urls import path

from .views import AppointmentsSummaryView, DashboardStatsView, RevenueReportView

urlpatterns = [
    path("analytics/dashboard", DashboardStatsView.as_view(), name="analytics-dashboard"),
    path("analytics/revenue", RevenueReportView.as_view(), name="analytics-revenue"),
    path(
        "analytics/appointments-summary",
        AppointmentsSummaryView.as_view(),
        name="analytics-appointments-summary",
    ),
]
