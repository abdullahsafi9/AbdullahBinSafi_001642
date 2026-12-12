from django.conf import settings
from django.db import models
from django.utils import timezone


class Department(models.Model):
    # A department is a clinic unit, for example Medicine or Eye.
    name = models.CharField(max_length=100, unique=True)
    floor = models.CharField(max_length=50)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(models.Model):
    # These are the specialization values listed in the assignment.
    SPECIALIZATION_CHOICES = [
        ("Medicine", "Medicine"),
        ("Child", "Child"),
        ("Skin", "Skin"),
        ("Eye", "Eye"),
    ]

    name = models.CharField(max_length=120)
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="doctors"
    )
    specialization = models.CharField(max_length=20, choices=SPECIALIZATION_CHOICES)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"


class PatientProfile(models.Model):
    # One-to-one means each Django account has at most one patient profile.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="patient_profile"
    )
    phone = models.CharField(max_length=20)
    address = models.TextField()

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class AppointmentRequest(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    # The patient is a built-in Django user; the doctor is a Doctor record.
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointment_requests"
    )
    doctor = models.ForeignKey(
        Doctor, on_delete=models.PROTECT, related_name="appointment_requests"
    )
    appointment_date = models.DateTimeField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.patient.username} - {self.doctor.name} - {self.appointment_date}"
