from datetime import timedelta

import pytest
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.billing.models import Bill
from apps.records.models import MedicalReport


@pytest.mark.django_db
def test_patient_cannot_access_other_patients_or_admin_analytics(
    api_client, patient_user, other_patient_user
):
    u1, p1 = patient_user
    _, p2 = other_patient_user

    api_client.force_authenticate(user=u1)

    # Scoped list returns only own patient profile
    list_res = api_client.get("/api/patients")
    assert list_res.status_code == 200
    assert [row["id"] for row in list_res.json()["data"]] == [p1.id]

    # Direct access to another patient's profile is denied
    other_res = api_client.get(f"/api/patients/{p2.id}")
    assert other_res.status_code in (403, 404)

    # Admin analytics forbidden for patients
    analytics_res = api_client.get("/api/analytics/dashboard")
    assert analytics_res.status_code == 403


@pytest.mark.django_db
def test_patient_cannot_create_doctor_or_bill(api_client, patient_user, create_user):
    u1, p1 = patient_user
    extra_doc_user = create_user("newdoc@test.com", "newdoc", role="DOCTOR")
    api_client.force_authenticate(user=u1)

    doc_res = api_client.post(
        "/api/doctors",
        {"userId": extra_doc_user.id, "specialization": "Dermatologist"},
        format="json",
    )
    assert doc_res.status_code == 403

    bill_res = api_client.post(
        "/api/billing",
        {"patientId": p1.id, "amount": 100},
        format="json",
    )
    assert bill_res.status_code == 403


@pytest.mark.django_db
def test_patient_cannot_approve_own_appointment_or_read_other_patient_bill(
    api_client, patient_user, other_patient_user, doctor_user
):
    u1, p1 = patient_user
    _, p2 = other_patient_user
    _, doc = doctor_user

    appt = Appointment.objects.create(
        patient=p1,
        doctor=doc,
        appointment_date=timezone.now() + timedelta(days=2),
        reason="Chest check",
    )
    other_bill = Bill.objects.create(patient=p2, amount="200.00", description="MRI")

    api_client.force_authenticate(user=u1)

    # Patient cannot self-approve appointment
    approve_res = api_client.patch(
        f"/api/appointments/{appt.id}",
        {"status": "APPROVED"},
        format="json",
    )
    assert approve_res.status_code == 403

    # Patient CAN cancel own appointment
    cancel_res = api_client.patch(
        f"/api/appointments/{appt.id}",
        {"status": "CANCELLED"},
        format="json",
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "CANCELLED"

    # Cannot see another patient's bill
    bill_detail = api_client.get(f"/api/billing/{other_bill.id}")
    assert bill_detail.status_code in (403, 404)


@pytest.mark.django_db
def test_doctor_can_only_prescribe_for_own_appointments_and_see_own_patients_reports(
    api_client, patient_user, other_patient_user, doctor_user, other_doctor_user
):
    _, p1 = patient_user
    _, p2 = other_patient_user
    doc_u1, doc1 = doctor_user
    _, doc2 = other_doctor_user

    appt_doc2 = Appointment.objects.create(
        patient=p2,
        doctor=doc2,
        appointment_date=timezone.now() + timedelta(days=1),
    )
    report_p1 = MedicalReport.objects.create(patient=p1, report_type="ECG", summary="Normal")
    report_p2 = MedicalReport.objects.create(patient=p2, report_type="MRI", summary="Normal")
    # p1 has appointment with doc1; p2 does NOT
    Appointment.objects.create(
        patient=p1,
        doctor=doc1,
        appointment_date=timezone.now() + timedelta(days=3),
    )

    api_client.force_authenticate(user=doc_u1)

    rx_forbidden = api_client.post(
        "/api/prescriptions",
        {"appointmentId": appt_doc2.id, "medicines": ["Aspirin 81mg"]},
        format="json",
    )
    assert rx_forbidden.status_code == 403

    reports_res = api_client.get("/api/medical-reports")
    assert reports_res.status_code == 200
    returned_ids = [r["id"] for r in reports_res.json()["data"]]
    assert report_p1.id in returned_ids
    assert report_p2.id not in returned_ids
