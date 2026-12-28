import json

import pytest


@pytest.mark.django_db
def test_medical_report_crud_and_flexible_abnormal_values(api_client, patient_user):
    pat_u, pat = patient_user
    api_client.force_authenticate(user=pat_u)

    create_res = api_client.post(
        "/api/medical-reports",
        {
            "patientId": pat.id,
            "reportType": "Lipid Panel",
            "summary": "Borderline LDL",
            "abnormalValues": json.dumps(
                [{"parameter": "LDL", "value": "135 mg/dL", "normalRange": "<100 mg/dL", "status": "high"}]
            ),
        },
        format="json",
    )
    assert create_res.status_code == 201
    report = create_res.json()
    assert report["reportType"] == "Lipid Panel"
    assert isinstance(report["abnormalValues"], list)
    assert report["abnormalValues"][0]["parameter"] == "LDL"

    del_res = api_client.delete(f"/api/medical-reports/{report['id']}")
    assert del_res.status_code == 204


@pytest.mark.django_db
def test_patient_profile_update_and_doctor_blood_group_filter(
    api_client, patient_user, other_patient_user, doctor_user
):
    pat_u, pat = patient_user
    doc_u, _ = doctor_user

    api_client.force_authenticate(user=pat_u)
    patch_res = api_client.patch(
        f"/api/patients/{pat.id}",
        {"bloodGroup": "AB+", "emergencyContact": "Mom 555-1234"},
        format="json",
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["bloodGroup"] == "AB+"

    api_client.force_authenticate(user=doc_u)
    filter_res = api_client.get("/api/patients?bloodGroup=AB%2B")
    assert filter_res.status_code == 200
    assert filter_res.json()["total"] == 1
    assert filter_res.json()["data"][0]["id"] == pat.id


@pytest.mark.django_db
def test_openapi_schema_uses_camel_case_properties_and_admin_loads(api_client, admin_user):
    schema_res = api_client.get("/api/schema/?format=json")
    assert schema_res.status_code == 200
    schema = schema_res.json()
    assert "/api/appointments" in schema["paths"]
    assert "/api/ai/predict-disease" in schema["paths"]
    user_props = schema["components"]["schemas"]["User"]["properties"]
    assert "firstName" in user_props
    assert "createdAt" in user_props

    # Django Admin login page renders
    admin_res = api_client.get("/admin/login/")
    assert admin_res.status_code == 200
