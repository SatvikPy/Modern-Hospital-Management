from rest_framework.routers import DefaultRouter

from .views import DoctorViewSet

router = DefaultRouter(trailing_slash=False)
router.register("doctors", DoctorViewSet, basename="doctor")

urlpatterns = router.urls
