from django.db import models


class Bill(models.Model):
    """Patient billing record optionally linked to an appointment."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PAID = "PAID", "Paid"
        CANCELLED = "CANCELLED", "Cancelled"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="bills",
    )
    appointment = models.ForeignKey(
        "appointments.Appointment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bills",
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    description = models.TextField(null=True, blank=True)
    due_date = models.CharField(max_length=32, null=True, blank=True)
    paid_at = models.CharField(max_length=64, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "bills"
        ordering = ["-created_at", "id"]

    def __str__(self) -> str:
        return f"Bill #{self.pk} - ${self.amount} ({self.status})"
