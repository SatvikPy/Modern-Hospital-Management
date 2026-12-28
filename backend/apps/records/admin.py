from django.contrib import admin

from .models import MedicalReport, Prescription


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("id", "appointment", "diagnosis", "created_at")
    search_fields = (
        "diagnosis",
        "appointment__patient__user__email",
        "appointment__doctor__user__email",
    )
    list_select_related = ("appointment__patient__user", "appointment__doctor__user")
    readonly_fields = ("created_at",)


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "report_type", "uploaded_at")
    list_filter = ("report_type",)
    search_fields = ("patient__user__email", "report_type", "summary")
    list_select_related = ("patient__user",)
    readonly_fields = ("uploaded_at",)
