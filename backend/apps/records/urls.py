from rest_framework.routers import DefaultRouter

from .views import MedicalReportViewSet, PrescriptionViewSet

router = DefaultRouter(trailing_slash=False)
router.register("prescriptions", PrescriptionViewSet, basename="prescription")
router.register("medical-reports", MedicalReportViewSet, basename="medical-report")

urlpatterns = router.urls
