from django.contrib import admin

from apps.billing.models import Bill
from apps.records.models import Prescription
from .models import Appointment


class PrescriptionInline(admin.TabularInline):
    model = Prescription
    extra = 0
    fields = ("diagnosis", "medicines", "instructions")


class BillInline(admin.TabularInline):
    model = Bill
    extra = 0
    fields = ("amount", "status", "description", "due_date")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "doctor", "appointment_date", "status", "created_at")
    list_filter = ("status", "doctor__specialization", "appointment_date")
    search_fields = (
        "patient__user__email",
        "patient__user__first_name",
        "doctor__user__email",
        "doctor__specialization",
        "reason",
    )
    list_select_related = ("patient__user", "doctor__user")
    date_hierarchy = "appointment_date"
    inlines = [PrescriptionInline, BillInline]
    readonly_fields = ("created_at",)
