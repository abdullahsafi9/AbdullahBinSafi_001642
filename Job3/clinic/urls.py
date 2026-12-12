from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import (
    api_root, DepartmentViewSet, DoctorViewSet,
    PatientRegistrationView, AppointmentViewSet
)

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("doctors", DoctorViewSet, basename="doctor")
router.register("appointments", AppointmentViewSet, basename="appointment")

urlpatterns = [
    path("", api_root, name="api-root"),
    path("token/", obtain_auth_token, name="api-token"),
    path("register/", PatientRegistrationView.as_view(), name="patient-register"),
    path("", include(router.urls)),
]
