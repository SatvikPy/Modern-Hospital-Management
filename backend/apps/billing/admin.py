from django.contrib import admin

from .models import Bill


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "amount", "status", "due_date", "paid_at", "created_at")
    list_filter = ("status",)
    search_fields = ("patient__user__email", "description")
    list_select_related = ("patient__user", "appointment")
    readonly_fields = ("created_at",)
