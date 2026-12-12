from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    floor = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} (Floor {self.floor})"


class AvailableDoctorManager(models.Manager):
    """Custom manager: Doctor.available_doctors returns only available doctors."""
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)


class Doctor(models.Model):
    class Specialization(models.TextChoices):
        MEDICINE = "Medicine", "Medicine"
        CHILD = "Child", "Child"
        SKIN = "Skin", "Skin"
        EYE = "Eye", "Eye"

    name = models.CharField(max_length=120)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="doctors")
    specialization = models.CharField(max_length=20, choices=Specialization.choices)
    joining_date = models.DateField()
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    is_available = models.BooleanField(default=True)

    objects = models.Manager()
    available_doctors = AvailableDoctorManager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"Dr. {self.name} - {self.specialization}"


class PatientProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="patient_profile")
    phone = models.CharField(max_length=20)
    address = models.TextField()

    def __str__(self):
        return self.user.get_username()


class AppointmentRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        REJECTED = "Rejected", "Rejected"

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointment_requests")
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="appointment_requests")
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["patient", "doctor", "appointment_date"], name="unique_patient_doctor_date")
        ]

    def __str__(self):
        return f"{self.patient} - {self.doctor} - {self.appointment_date}"
