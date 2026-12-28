from rest_framework.routers import DefaultRouter

from .views import BillViewSet

router = DefaultRouter(trailing_slash=False)
router.register("billing", BillViewSet, basename="bill")

urlpatterns = router.urls
