from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import generics, permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from .pagination import DoctorPagination

from .models import Department, Doctor, AppointmentRequest
from .permissions import PublicReadTokenWriteAdminDelete
from .serializers import (
    DepartmentSerializer, DoctorSerializer,
    PatientRegistrationSerializer, AppointmentRequestSerializer
)

User = get_user_model()


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [PublicReadTokenWriteAdminDelete]


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.select_related("department").all()
    serializer_class = DoctorSerializer
    pagination_class = DoctorPagination
    permission_classes = [PublicReadTokenWriteAdminDelete]
    # SearchFilter supports ?search=doctor-name or ?search=department-name.
    search_fields = ["name", "department__name"]
    # django-filter supports ?specialization=Skin&is_available=true.
    filterset_fields = ["specialization", "is_available"]


class PatientRegistrationView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PatientRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Signed, time-limited activation token. The email address is not trusted as proof alone.
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_url = f"{settings.SITE_BASE_URL}/activate/{uid}/{token}/"

        send_mail(
            subject="Activate your Green Life Clinic account",
            message=(
                f"Hello {user.first_name or user.username},\n\n"
                "Please activate your patient account by opening this link:\n"
                f"{activation_url}\n\n"
                "If you did not register, you can ignore this email."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return Response(
            {"message": "Registration received. Check your email to activate your account."},
            status=status.HTTP_201_CREATED,
        )


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentRequestSerializer

    def get_queryset(self):
        # Patients see only their own appointments; staff can see all.
        queryset = AppointmentRequest.objects.select_related("patient", "doctor")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(patient=self.request.user)

    def get_permissions(self):
        # Reading one's appointments and creating a request require login.
        # Only staff may update/delete an appointment request.
        if self.action in ["update", "partial_update", "destroy"]:
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def api_root(request):
    return Response({
        "message": "Green Life Clinic REST API",
        "departments": "/api/departments/",
        "doctors": "/api/doctors/",
        "register_patient": "/api/register/",
        "appointments": "/api/appointments/",
        "get_token": "/api/token/",
    })
