from datetime import timedelta

import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_end_to_end_appointment_prescription_and_billing_workflow(
    api_client, patient_user, doctor_user, admin_user
):
    pat_u, pat = patient_user
    doc_u, doc = doctor_user

    # 1. Patient books appointment
    api_client.force_authenticate(user=pat_u)
    book_res = api_client.post(
        "/api/appointments",
        {
            "patientId": pat.id,
            "doctorId": doc.id,
            "appointmentDate": (timezone.now() + timedelta(days=2)).isoformat(),
            "reason": "Annual cardiac screening",
        },
        format="json",
    )
    assert book_res.status_code == 201
    appt_id = book_res.json()["id"]
    assert book_res.json()["status"] == "PENDING"

    # 2. Doctor approves, completes, and writes prescription (array medicines)
    api_client.force_authenticate(user=doc_u)
    approve_res = api_client.patch(f"/api/appointments/{appt_id}", {"status": "APPROVED"}, format="json")
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "APPROVED"

    complete_res = api_client.patch(f"/api/appointments/{appt_id}", {"status": "COMPLETED"}, format="json")
    assert complete_res.status_code == 200

    rx_res = api_client.post(
        "/api/prescriptions",
        {
            "appointmentId": appt_id,
            "medicines": ["Atorvastatin 20mg", "Aspirin 81mg"],
            "diagnosis": "Preventive Cardiology",
            "instructions": "Take daily after dinner",
        },
        format="json",
    )
    assert rx_res.status_code == 201
    assert rx_res.json()["medicines"] == ["Atorvastatin 20mg", "Aspirin 81mg"]

    # 3. Admin creates bill and marks it PAID (auto sets paidAt)
    api_client.force_authenticate(user=admin_user)
    bill_res = api_client.post(
        "/api/billing",
        {
            "patientId": pat.id,
            "appointmentId": appt_id,
            "amount": 150.0,
            "description": "Cardiac consultation",
        },
        format="json",
    )
    assert bill_res.status_code == 201
    bill_id = bill_res.json()["id"]
    assert bill_res.json()["status"] == "PENDING"

    paid_res = api_client.patch(f"/api/billing/{bill_id}", {"status": "PAID"}, format="json")
    assert paid_res.status_code == 200
    assert paid_res.json()["status"] == "PAID"
    assert paid_res.json()["paidAt"] is not None

    # 4. Patient filters own prescriptions and bills via camelCase query params
    api_client.force_authenticate(user=pat_u)
    pat_rx = api_client.get(f"/api/prescriptions?patientId={pat.id}")
    assert pat_rx.status_code == 200
    assert pat_rx.json()["total"] == 1

    pat_bills = api_client.get(f"/api/billing?patientId={pat.id}&status=PAID")
    assert pat_bills.status_code == 200
    assert pat_bills.json()["total"] == 1
    assert pat_bills.json()["data"][0]["amount"] == 150.0


@pytest.mark.django_db
def test_doctor_directory_public_filtering_and_pagination(api_client, doctor_user, other_doctor_user):
    res = api_client.get("/api/doctors?specialization=Cardio&page=1&limit=10")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 1
    assert body["page"] == 1
    assert body["limit"] == 10
    assert body["data"][0]["specialization"] == "Cardiologist"
    assert isinstance(body["data"][0]["consultationFee"], float)
