from django.contrib import admin

from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("id", "doctor_name", "specialization", "experience", "consultation_fee", "created_at")
    list_filter = ("specialization",)
    search_fields = ("user__email", "user__username", "user__first_name", "user__last_name", "specialization")
    list_select_related = ("user",)
    readonly_fields = ("created_at",)

    @admin.display(description="Doctor")
    def doctor_name(self, obj: Doctor) -> str:
        return f"Dr. {obj.user.get_full_name() or obj.user.username}"
