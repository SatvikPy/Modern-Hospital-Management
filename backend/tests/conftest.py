import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.doctors.models import Doctor
from apps.patients.models import Patient


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def create_user(db):
    def _make(
        email: str,
        username: str,
        role: str = User.Role.PATIENT,
        password: str = "password123",
        first_name: str = "Test",
        last_name: str = "User",
    ) -> User:
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            first_name=first_name,
            last_name=last_name,
        )
        return user

    return _make


@pytest.fixture
def patient_user(create_user):
    user = create_user("pat1@test.com", "pat1", User.Role.PATIENT, first_name="John", last_name="Doe")
    patient = Patient.objects.create(user=user, age=32, gender="Male", blood_group="O+")
    return user, patient


@pytest.fixture
def other_patient_user(create_user):
    user = create_user("pat2@test.com", "pat2", User.Role.PATIENT, first_name="Jane", last_name="Smith")
    patient = Patient.objects.create(user=user, age=28, gender="Female", blood_group="A+")
    return user, patient


@pytest.fixture
def doctor_user(create_user):
    user = create_user("doc1@test.com", "doc1", User.Role.DOCTOR, first_name="Michael", last_name="Johnson")
    doctor = Doctor.objects.create(
        user=user,
        specialization="Cardiologist",
        experience=10,
        qualification="MD, FACC",
        consultation_fee="150.00",
    )
    return user, doctor


@pytest.fixture
def other_doctor_user(create_user):
    user = create_user("doc2@test.com", "doc2", User.Role.DOCTOR, first_name="Priya", last_name="Patel")
    doctor = Doctor.objects.create(
        user=user,
        specialization="Neurologist",
        experience=8,
        qualification="MD, PhD",
        consultation_fee="180.00",
    )
    return user, doctor


@pytest.fixture
def admin_user(create_user):
    return create_user("admin@test.com", "admin_test", User.Role.ADMIN, first_name="Sarah", last_name="Admin")
