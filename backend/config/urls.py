from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

admin.site.site_header = "Modern Hospital Management Administration"
admin.site.site_title = "MediCore HMS Admin"
admin.site.index_title = "Hospital Management Portal"

api_patterns = [
    path("", include("apps.accounts.urls")),
    path("", include("apps.patients.urls")),
    path("", include("apps.doctors.urls")),
    path("", include("apps.appointments.urls")),
    path("", include("apps.records.urls")),
    path("", include("apps.billing.urls")),
    path("", include("apps.analytics.urls")),
    path("", include("apps.ai_assistant.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(api_patterns)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
