import pytest


@pytest.mark.django_db
def test_health_check(api_client):
    res = api_client.get("/api/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


@pytest.mark.django_db
def test_register_patient_creates_profile_and_returns_camel_case_tokens(api_client):
    res = api_client.post(
        "/api/auth/register",
        {
            "username": "newpatient",
            "email": "newpatient@example.com",
            "password": "password123",
            "role": "PATIENT",
            "firstName": "Alice",
            "lastName": "Walker",
        },
        format="json",
    )
    assert res.status_code == 201
    body = res.json()
    assert "accessToken" in body
    assert "refreshToken" in body
    assert body["user"]["email"] == "newpatient@example.com"
    assert body["user"]["firstName"] == "Alice"
    assert body["user"]["role"] == "PATIENT"

    # Patient profile should have been auto-created
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {body['accessToken']}")
    patients_res = api_client.get("/api/patients")
    assert patients_res.status_code == 200
    assert patients_res.json()["total"] == 1


@pytest.mark.django_db
def test_login_refresh_and_me_flow(api_client, patient_user):
    user, _ = patient_user
    login_res = api_client.post(
        "/api/auth/login",
        {"email": user.email, "password": "password123"},
        format="json",
    )
    assert login_res.status_code == 200
    tokens = login_res.json()

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['accessToken']}")
    me_res = api_client.get("/api/auth/me")
    assert me_res.status_code == 200
    assert me_res.json()["email"] == user.email

    refresh_res = api_client.post(
        "/api/auth/refresh",
        {"refreshToken": tokens["refreshToken"]},
        format="json",
    )
    assert refresh_res.status_code == 200
    assert refresh_res.json()["accessToken"]
    assert refresh_res.json()["refreshToken"] != tokens["refreshToken"]


@pytest.mark.django_db
def test_invalid_login_returns_error_key(api_client, patient_user):
    user, _ = patient_user
    res = api_client.post(
        "/api/auth/login",
        {"email": user.email, "password": "wrong-password"},
        format="json",
    )
    assert res.status_code == 401
    assert "error" in res.json()
