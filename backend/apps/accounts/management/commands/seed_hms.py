from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Bill
from apps.doctors.models import Doctor
from apps.patients.models import Patient
from apps.records.models import MedicalReport, Prescription


class Command(BaseCommand):
    help = "Idempotently seed demo users, doctors, patients, appointments, prescriptions, reports, and bills."

    @transaction.atomic
    def handle(self, *args, **options):
        def get_or_create_user(email: str, username: str, role: str, first_name: str, last_name: str, phone: str | None = None) -> User:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": username,
                    "role": role,
                    "first_name": first_name,
                    "last_name": last_name,
                    "phone": phone,
                    "is_staff": role == User.Role.ADMIN,
                    "is_superuser": role == User.Role.ADMIN,
                },
            )
            if created:
                user.set_password("password123")
                user.save()
            return user

        admin_user = get_or_create_user("admin@demo.com", "admin", User.Role.ADMIN, "Sarah", "Admin")
        doc_u1 = get_or_create_user("doctor@demo.com", "dr_johnson", User.Role.DOCTOR, "Michael", "Johnson", "+1-555-000-0002")
        doc_u2 = get_or_create_user("doctor2@demo.com", "dr_patel", User.Role.DOCTOR, "Priya", "Patel", "+1-555-000-0003")
        doc_u3 = get_or_create_user("doctor3@demo.com", "dr_chen", User.Role.DOCTOR, "David", "Chen", "+1-555-000-0004")

        pat_u1 = get_or_create_user("patient@demo.com", "patient_demo", User.Role.PATIENT, "John", "Doe", "+1-555-000-0010")
        pat_u2 = get_or_create_user("patient2@demo.com", "jane_smith", User.Role.PATIENT, "Jane", "Smith", "+1-555-000-0011")
        pat_u3 = get_or_create_user("patient3@demo.com", "robert_brown", User.Role.PATIENT, "Robert", "Brown", "+1-555-000-0012")

        extra_doctors = [
            ("Lisa", "Wang", "dr_wang@demo.com", "Endocrinologist", 10, "170.00", "MD - Yale"),
            ("James", "Rivera", "dr_rivera@demo.com", "Gastroenterologist", 7, "155.00", "MD - Duke"),
            ("Emma", "Kim", "dr_kim@demo.com", "Dermatologist", 5, "130.00", "MD - Columbia"),
            ("Carlos", "Martinez", "dr_martinez@demo.com", "Orthopedic", 11, "175.00", "MD - Penn"),
            ("Aisha", "Okafor", "dr_okafor@demo.com", "Ophthalmologist", 9, "145.00", "MD - UCSF"),
        ]
        for first, last, email, spec, exp, fee, qual in extra_doctors:
            u = get_or_create_user(email, email.split("@")[0], User.Role.DOCTOR, first, last)
            Doctor.objects.get_or_create(
                user=u,
                defaults={
                    "specialization": spec,
                    "experience": exp,
                    "qualification": qual,
                    "consultation_fee": fee,
                    "availability": "Mon-Fri",
                },
            )

        doctor1, _ = Doctor.objects.get_or_create(
            user=doc_u1,
            defaults={
                "specialization": "Cardiologist",
                "experience": 12,
                "qualification": "MD, FACC - Harvard Medical School",
                "consultation_fee": "150.00",
                "availability": "Mon-Fri 9am-5pm",
            },
        )
        doctor2, _ = Doctor.objects.get_or_create(
            user=doc_u2,
            defaults={
                "specialization": "Neurologist",
                "experience": 8,
                "qualification": "MD, PhD - Johns Hopkins",
                "consultation_fee": "180.00",
                "availability": "Mon-Thu 10am-4pm",
            },
        )
        doctor3, _ = Doctor.objects.get_or_create(
            user=doc_u3,
            defaults={
                "specialization": "Pulmonologist",
                "experience": 15,
                "qualification": "MD - Stanford School of Medicine",
                "consultation_fee": "160.00",
                "availability": "Tue-Sat 8am-3pm",
            },
        )

        patient1, _ = Patient.objects.get_or_create(
            user=pat_u1,
            defaults={
                "age": 41,
                "gender": "Male",
                "blood_group": "O+",
                "address": "123 Main St, Springfield, IL 62701",
                "medical_history": "Hypertension (controlled), Mild asthma, Penicillin allergy",
                "emergency_contact": "Mary Doe (+1-555-000-0099)",
            },
        )
        patient2, _ = Patient.objects.get_or_create(
            user=pat_u2,
            defaults={
                "age": 36,
                "gender": "Female",
                "blood_group": "A+",
                "address": "456 Oak Ave, Chicago, IL 60601",
                "medical_history": "Type 2 Diabetes (managed), Sulfa allergy",
                "emergency_contact": "Alex Smith (+1-555-000-0088)",
            },
        )
        patient3, _ = Patient.objects.get_or_create(
            user=pat_u3,
            defaults={
                "age": 51,
                "gender": "Male",
                "blood_group": "B-",
                "address": "789 Pine Rd, Naperville, IL 60540",
                "medical_history": "Hyperlipidemia",
                "emergency_contact": "Laura Brown (+1-555-000-0077)",
            },
        )

        now = timezone.now()
        if not Appointment.objects.filter(patient=patient1).exists():
            a1 = Appointment.objects.create(
                patient=patient1, doctor=doctor1, appointment_date=now + timedelta(days=3),
                status=Appointment.Status.APPROVED, reason="Routine cardiac check-up", notes="Bring previous ECG results",
            )
            Appointment.objects.create(
                patient=patient1, doctor=doctor2, appointment_date=now + timedelta(days=7),
                status=Appointment.Status.PENDING, reason="Recurring headaches",
            )
            a3 = Appointment.objects.create(
                patient=patient1, doctor=doctor1, appointment_date=now - timedelta(days=10),
                status=Appointment.Status.COMPLETED, reason="Hypertension follow-up", notes="BP was 138/88",
            )
            a4 = Appointment.objects.create(
                patient=patient1, doctor=doctor3, appointment_date=now - timedelta(days=30),
                status=Appointment.Status.COMPLETED, reason="Asthma review", notes="Lung function improved",
            )

            Prescription.objects.create(
                appointment=a3,
                medicines=["Amlodipine 5mg once daily", "Lisinopril 10mg once daily"],
                instructions="Take in the morning with food. Monitor blood pressure daily.",
                diagnosis="Essential Hypertension",
            )
            Prescription.objects.create(
                appointment=a4,
                medicines=["Salbutamol 100mcg inhaler PRN", "Budesonide 200mcg twice daily"],
                instructions="Use salbutamol only when needed. Rinse mouth after budesonide.",
                diagnosis="Mild Persistent Asthma",
            )

            Bill.objects.create(
                patient=patient1, appointment=a3, amount="150.00", status=Bill.Status.PAID,
                description="Cardiology consultation + ECG interpretation",
                due_date=(now - timedelta(days=3)).date().isoformat(),
                paid_at=(now - timedelta(days=3)).isoformat(),
            )
            Bill.objects.create(
                patient=patient1, appointment=a4, amount="160.00", status=Bill.Status.PAID,
                description="Pulmonology consultation + PFT",
                due_date=(now - timedelta(days=25)).date().isoformat(),
                paid_at=(now - timedelta(days=25)).isoformat(),
            )
            Bill.objects.create(
                patient=patient1, appointment=a1, amount="150.00", status=Bill.Status.PENDING,
                description="Upcoming cardiology consultation",
                due_date=(now + timedelta(days=5)).date().isoformat(),
            )
            Bill.objects.create(
                patient=patient1, appointment=None, amount="85.00", status=Bill.Status.PENDING,
                description="CBC + Lipid panel lab work",
                due_date=(now + timedelta(days=10)).date().isoformat(),
            )

        if not Appointment.objects.filter(patient=patient2).exists():
            p2a1 = Appointment.objects.create(
                patient=patient2, doctor=doctor1, appointment_date=now + timedelta(days=2),
                status=Appointment.Status.APPROVED, reason="Diabetes and heart check",
            )
            p2a2 = Appointment.objects.create(
                patient=patient2, doctor=doctor2, appointment_date=now - timedelta(days=5),
                status=Appointment.Status.COMPLETED, reason="Memory concerns", notes="MRI ordered",
            )
            Prescription.objects.create(
                appointment=p2a1,
                medicines=["Metformin 500mg twice daily", "Atorvastatin 20mg at bedtime"],
                instructions="Take Metformin with meals. Monitor blood glucose regularly.",
                diagnosis="Type 2 Diabetes + Dyslipidemia",
            )
            Prescription.objects.create(
                appointment=p2a2,
                medicines=["Memantine 10mg once daily", "Aspirin 81mg once daily"],
                instructions="Take with evening meal.",
                diagnosis="Memory Support + Cardiovascular Prevention",
            )
            Bill.objects.create(
                patient=patient2, appointment=p2a1, amount="150.00", status=Bill.Status.PENDING,
                description="Cardiology consultation", due_date=(now + timedelta(days=4)).date().isoformat(),
            )
            Bill.objects.create(
                patient=patient2, appointment=p2a2, amount="180.00", status=Bill.Status.PAID,
                description="Neurology consultation + MRI referral",
                due_date=(now - timedelta(days=2)).date().isoformat(),
                paid_at=(now - timedelta(days=2)).isoformat(),
            )

        if not Appointment.objects.filter(patient=patient3).exists():
            Appointment.objects.create(
                patient=patient3, doctor=doctor2, appointment_date=now + timedelta(days=14),
                status=Appointment.Status.PENDING, reason="Sleep problems",
            )
            Appointment.objects.create(
                patient=patient3, doctor=doctor1, appointment_date=now - timedelta(days=20),
                status=Appointment.Status.CANCELLED, reason="Chest pain screening", notes="Patient rescheduled",
            )
            Bill.objects.create(
                patient=patient3, appointment=None, amount="95.00", status=Bill.Status.PENDING,
                description="Lipid panel and metabolic panel", due_date=(now + timedelta(days=7)).date().isoformat(),
            )

        if not MedicalReport.objects.filter(patient=patient1).exists():
            MedicalReport.objects.create(
                patient=patient1,
                report_type="Blood Test",
                summary="CBC — Hemoglobin: 13.8 g/dL, WBC: 7,200/uL, Cholesterol: 210 mg/dL (Borderline).",
                abnormal_values=[{"parameter": "Cholesterol", "value": "210 mg/dL", "normalRange": "<200 mg/dL", "status": "high"}],
            )
            MedicalReport.objects.create(
                patient=patient1,
                report_type="ECG",
                summary="12-lead ECG — Normal sinus rhythm 72 bpm. No ST-segment changes.",
            )
            MedicalReport.objects.create(
                patient=patient2,
                report_type="HbA1c Test",
                summary="Glycated Hemoglobin: 7.2% (Above target). Fasting Glucose: 126 mg/dL.",
                abnormal_values=[{"parameter": "HbA1c", "value": "7.2 %", "normalRange": "<5.7 %", "status": "high"}],
            )

        self.stdout.write(self.style.SUCCESS(f"Seeded HMS demo data (admin={admin_user.email})."))
