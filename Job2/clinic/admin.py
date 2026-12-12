from django.contrib import admin
from .models import Department, Doctor, PatientProfile, AppointmentRequest

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "floor")
    search_fields = ("name",)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "specialization", "consultation_fee", "is_available")
    list_filter = ("department", "specialization", "is_available")
    search_fields = ("name",)

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")
    search_fields = ("user__username", "phone")

@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "appointment_date", "status", "created_at")
    list_filter = ("status", "appointment_date")
    search_fields = ("patient__username", "doctor__name")
