from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Department, Doctor, PatientProfile, AppointmentRequest

User = get_user_model()


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "floor"]


class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id", "name", "department", "department_name", "specialization",
            "joining_date", "consultation_fee", "is_available"
        ]


class PatientRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20)
    address = serializers.CharField()

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value

    def create(self, validated_data):
        phone = validated_data.pop("phone")
        address = validated_data.pop("address")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.is_active = False  # Account stays disabled until email link is opened.
        user.set_password(password)
        user.save()
        PatientProfile.objects.create(user=user, phone=phone, address=address)
        return user


class AppointmentRequestSerializer(serializers.ModelSerializer):
    patient_username = serializers.CharField(source="patient.username", read_only=True)
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)

    class Meta:
        model = AppointmentRequest
        fields = [
            "id", "patient", "patient_username", "doctor", "doctor_name",
            "appointment_date", "problem", "status", "created_at"
        ]
        read_only_fields = ["patient", "status", "created_at"]

    def validate_doctor(self, doctor):
        if not doctor.is_available:
            raise serializers.ValidationError("This doctor is currently unavailable.")
        return doctor

    def create(self, validated_data):
        # A patient can only create an appointment for their own account.
        validated_data["patient"] = self.context["request"].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # Only clinic staff may change status; view permissions also enforce this.
        old_status = instance.status
        updated = super().update(instance, validated_data)
        if updated.status != old_status and updated.status in ["Approved", "Rejected"]:
            from django.core.mail import send_mail
            patient_email = updated.patient.email
            if patient_email:
                send_mail(
                    subject=f"Your Green Life Clinic appointment was {updated.status.lower()}",
                    message=(
                        f"Hello {updated.patient.get_full_name() or updated.patient.username},\n\n"
                        f"Your appointment request with Dr. {updated.doctor.name} "
                        f"for {updated.appointment_date:%Y-%m-%d %H:%M} "
                        f"has been {updated.status.lower()}.\n\n"
                        "Green Life Clinic"
                    ),
                    from_email=None,
                    recipient_list=[patient_email],
                    fail_silently=False,
                )
        return updated
