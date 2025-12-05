from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views_auth import *
from .views import (
        FarmProfileViewSet,
        FieldPlotViewSet,
        SensorViewSet,
        SensorReadingViewSet,
        AnomalyEventViewSet,
        AgentRecommendationViewSet
    )

router = DefaultRouter()
router.register(r'farms', FarmProfileViewSet)
router.register(r'plots', FieldPlotViewSet)
router.register(r'sensors', SensorViewSet)
router.register(r'readings', SensorReadingViewSet)
router.register(r'anomalies', AnomalyEventViewSet)
router.register(r'recommendations', AgentRecommendationViewSet)

urlpatterns = [
        path('api/', include(router.urls)),
        path('auth/login/', TokenObtainPairView.as_view(), name='login'),
        path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
        path('auth/me/', ObtainAuthUserView.as_view(), name='profile'),]