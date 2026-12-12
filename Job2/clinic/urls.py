from django.urls import path
from .views import (
    HomeView, PatientRegisterView, PatientLoginView, PatientLogoutView,
    ProfileUpdateView, StaffDoctorListView, StaffDoctorCreateView,
    StaffDoctorUpdateView, StaffDoctorDeleteView, AppointmentCreateView,
    MyAppointmentsView, StaffAppointmentListView, AppointmentDecisionView,
)

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("register/", PatientRegisterView.as_view(), name="register"),
    path("login/", PatientLoginView.as_view(), name="login"),
    path("logout/", PatientLogoutView.as_view(), name="logout"),
    path("profile/", ProfileUpdateView.as_view(), name="profile"),
    path("appointments/request/", AppointmentCreateView.as_view(), name="request_appointment"),
    path("appointments/mine/", MyAppointmentsView.as_view(), name="my_appointments"),
    path("staff/doctors/", StaffDoctorListView.as_view(), name="staff_doctors"),
    path("staff/doctors/add/", StaffDoctorCreateView.as_view(), name="doctor_add"),
    path("staff/doctors/<int:pk>/edit/", StaffDoctorUpdateView.as_view(), name="doctor_edit"),
    path("staff/doctors/<int:pk>/delete/", StaffDoctorDeleteView.as_view(), name="doctor_delete"),
    path("staff/appointments/", StaffAppointmentListView.as_view(), name="staff_appointments"),
    path("staff/appointments/<int:pk>/<str:decision>/", AppointmentDecisionView.as_view(), name="appointment_decision"),
]
