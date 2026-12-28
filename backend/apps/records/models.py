from django.db import models


class Prescription(models.Model):
    """Doctor prescription attached to a medical appointment."""

    appointment = models.ForeignKey(
        "appointments.Appointment",
        on_delete=models.CASCADE,
        related_name="prescriptions",
    )
    medicines = models.JSONField(default=list)
    instructions = models.TextField(null=True, blank=True)
    diagnosis = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "prescriptions"
        ordering = ["-created_at", "id"]

    def __str__(self) -> str:
        return f"Prescription #{self.pk} for Appointment #{self.appointment_id}"


class MedicalReport(models.Model):
    """Diagnostic medical report and parsed abnormality metadata for a patient."""

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="medical_reports",
    )
    report_type = models.CharField(max_length=120, null=True, blank=True)
    report_file = models.TextField(null=True, blank=True)
    summary = models.TextField(null=True, blank=True)
    abnormal_values = models.JSONField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "medical_reports"
        ordering = ["-uploaded_at", "id"]

    def __str__(self) -> str:
        return f"{self.report_type or 'Medical Report'} (#{self.pk})"
