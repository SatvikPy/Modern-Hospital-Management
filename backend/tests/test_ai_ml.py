import pytest


@pytest.mark.django_db
def test_ai_endpoints_require_authentication(api_client):
    res = api_client.post("/api/ai/predict-disease", {"symptoms": ["fever"]}, format="json")
    assert res.status_code == 401


@pytest.mark.django_db
def test_ml_disease_prediction_and_doctor_recommendation(
    api_client, patient_user, doctor_user, other_doctor_user
):
    pat_u, _ = patient_user
    api_client.force_authenticate(user=pat_u)

    pred_res = api_client.post(
        "/api/ai/predict-disease",
        {"symptoms": ["frequent urination", "excessive thirst", "blurred vision", "fatigue"]},
        format="json",
    )
    assert pred_res.status_code == 200
    pred = pred_res.json()
    assert pred["disease"] == "Diabetes"
    assert pred["recommendedSpecialist"] == "Endocrinologist"
    assert 0.4 <= pred["confidence"] <= 1.0
    assert len(pred["precautions"]) > 0

    # Test natural/synonym phrasing for hypertension -> Cardiologist
    cardio_res = api_client.post(
        "/api/ai/predict-disease",
        {"symptoms": ["high blood pressure", "dizziness", "chest pain", "pounding heartbeat"]},
        format="json",
    )
    assert cardio_res.status_code == 200
    assert cardio_res.json()["disease"] == "Hypertension"

    rec_res = api_client.post(
        "/api/ai/recommend-doctor",
        {"disease": "Hypertension"},
        format="json",
    )
    assert rec_res.status_code == 200
    rec = rec_res.json()
    assert rec["specialist"] == "Cardiologist"
    assert len(rec["matchingDoctors"]) == 1
    assert rec["matchingDoctors"][0]["specialization"] == "Cardiologist"


@pytest.mark.django_db
def test_ai_report_analyzer_detects_abnormal_values_and_urgency(api_client, patient_user):
    pat_u, _ = patient_user
    api_client.force_authenticate(user=pat_u)

    res = api_client.post(
        "/api/ai/analyze-report",
        {
            "reportType": "Blood Test",
            "reportText": "Hemoglobin: 9.8 g/dL. Fasting Glucose: 145 mg/dL. Cholesterol: 230 mg/dL.",
        },
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert body["urgencyLevel"] == "medium"
    assert len(body["abnormalValues"]) == 3
    params = {v["parameter"] for v in body["abnormalValues"]}
    assert {"Hemoglobin", "Blood Glucose", "Cholesterol"} <= params


@pytest.mark.django_db
def test_ai_chatbot_responds_with_guidance(api_client, patient_user):
    pat_u, _ = patient_user
    api_client.force_authenticate(user=pat_u)

    res = api_client.post(
        "/api/ai/chatbot",
        {"message": "What are symptoms of diabetes?", "conversationHistory": []},
        format="json",
    )
    assert res.status_code == 200
    body = res.json()
    assert "diabetes" in body["response"].lower() or "glucose" in body["response"].lower()
    assert len(body["sources"]) >= 1
