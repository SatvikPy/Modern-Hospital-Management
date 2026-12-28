from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "user_email", "user_name", "age", "gender", "blood_group", "created_at")
    list_filter = ("blood_group", "gender")
    search_fields = ("user__email", "user__username", "user__first_name", "user__last_name")
    list_select_related = ("user",)
    readonly_fields = ("created_at",)

    @admin.display(description="Email", ordering="user__email")
    def user_email(self, obj: Patient) -> str:
        return obj.user.email

    @admin.display(description="Name")
    def user_name(self, obj: Patient) -> str:
        return obj.user.get_full_name() or obj.user.username
