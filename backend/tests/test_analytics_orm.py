from datetime import timedelta

import pytest
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.billing.models import Bill


@pytest.mark.django_db
def test_analytics_dashboard_revenue_and_appointments_summary(
    api_client, admin_user, patient_user, doctor_user
):
    _, pat = patient_user
    _, doc = doctor_user

    Appointment.objects.create(
        patient=pat,
        doctor=doc,
        appointment_date=timezone.now(),
        status=Appointment.Status.COMPLETED,
    )
    Appointment.objects.create(
        patient=pat,
        doctor=doc,
        appointment_date=timezone.now() + timedelta(days=1),
        status=Appointment.Status.PENDING,
    )
    Bill.objects.create(patient=pat, amount="150.00", status=Bill.Status.PAID)
    Bill.objects.create(patient=pat, amount="75.00", status=Bill.Status.PENDING)

    api_client.force_authenticate(user=admin_user)

    dash_res = api_client.get("/api/analytics/dashboard")
    assert dash_res.status_code == 200
    dash = dash_res.json()
    assert dash["totalPatients"] == 1
    assert dash["totalDoctors"] == 1
    assert dash["totalAppointments"] == 2
    assert dash["pendingAppointments"] == 1
    assert dash["completedAppointments"] == 1
    assert dash["totalRevenue"] == 150.0
    assert len(dash["topDoctors"]) == 1
    assert dash["topDoctors"][0]["appointmentCount"] == 2

    rev_res = api_client.get("/api/analytics/revenue?period=month")
    assert rev_res.status_code == 200
    rev = rev_res.json()
    assert rev["period"] == "month"
    assert rev["totalRevenue"] == 150.0
    assert rev["paidCount"] == 1
    assert rev["pendingCount"] == 1
    assert len(rev["data"]) == 12

    summary_res = api_client.get("/api/analytics/appointments-summary")
    assert summary_res.status_code == 200
    summary = summary_res.json()
    assert len(summary["byMonth"]) == 12
    assert summary["bySpecialization"][0]["specialization"] == "Cardiologist"


@pytest.mark.django_db
def test_appointments_list_avoids_n_plus_one_queries(
    api_client, admin_user, patient_user, doctor_user, django_assert_num_queries
):
    _, pat = patient_user
    _, doc = doctor_user
    for i in range(5):
        Appointment.objects.create(
            patient=pat,
            doctor=doc,
            appointment_date=timezone.now() + timedelta(days=i + 1),
            reason=f"Visit {i}",
        )

    api_client.force_authenticate(user=admin_user)
    # Count query + select_related data query = 2 SQL queries regardless of row count
    with django_assert_num_queries(2):
        res = api_client.get("/api/appointments")
    assert res.status_code == 200
    assert res.json()["total"] == 5


@pytest.mark.django_db
def test_openapi_schema_and_swagger_ui_serve(api_client):
    schema_res = api_client.get("/api/schema/")
    assert schema_res.status_code == 200
    docs_res = api_client.get("/api/docs/")
    assert docs_res.status_code == 200
