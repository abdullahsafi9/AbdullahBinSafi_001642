from django.contrib import admin
from .models import Department, Doctor, PatientProfile, AppointmentRequest


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "floor")
    search_fields = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "specialization", "joining_date", "consultation_fee", "is_available")
    list_filter = ("specialization", "is_available", "department")
    search_fields = ("name", "department__name")


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")
    search_fields = ("user__username", "user__email", "phone")


@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "appointment_date", "status")
    list_filter = ("status", "appointment_date")
    search_fields = ("patient__username", "doctor__name")
