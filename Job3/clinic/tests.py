from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Department, Doctor

User = get_user_model()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ClinicAPITests(APITestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Medicine", floor="2nd Floor")
        self.doctor = Doctor.objects.create(
            name="Amina Rahman",
            department=self.department,
            specialization="Medicine",
            joining_date=date.today(),
            consultation_fee="800.00",
            is_available=True,
        )
        self.user = User.objects.create_user(username="patient1", password="StrongPass123!")
        self.token = Token.objects.create(user=self.user)

    # Test 1: public users can read the doctor list.
    def test_anyone_can_read_doctors(self):
        response = self.client.get("/api/doctors/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    # Test 2: an unauthenticated user cannot add a doctor.
    def test_anonymous_user_cannot_create_doctor(self):
        response = self.client.post("/api/doctors/", {
            "name": "New Doctor",
            "department": self.department.id,
            "specialization": "Child",
            "joining_date": str(date.today()),
            "consultation_fee": "700.00",
            "is_available": True,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # Test 3: a token user can create a doctor but cannot delete one.
    def test_token_user_can_create_but_cannot_delete_doctor(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        create_response = self.client.post("/api/doctors/", {
            "name": "New Doctor",
            "department": self.department.id,
            "specialization": "Child",
            "joining_date": str(date.today()),
            "consultation_fee": "700.00",
            "is_available": True,
        }, format="json")
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        delete_response = self.client.delete(f"/api/doctors/{self.doctor.id}/")
        self.assertEqual(delete_response.status_code, status.HTTP_403_FORBIDDEN)

    # Test 4: only staff can delete a doctor.
    def test_admin_can_delete_doctor(self):
        admin = User.objects.create_superuser(
            username="clinicadmin", email="admin@example.com", password="StrongPass123!"
        )
        admin_token = Token.objects.create(user=admin)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {admin_token.key}")
        response = self.client.delete(f"/api/doctors/{self.doctor.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    # Test 5: doctor list search and filters work.
    def test_doctor_search_and_filter(self):
        response = self.client.get("/api/doctors/?search=Medicine&specialization=Medicine&is_available=true")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    # Test 6: pagination uses five records per page.
    def test_doctor_pagination_is_five_per_page(self):
        for number in range(6):
            Doctor.objects.create(
                name=f"Doctor {number}",
                department=self.department,
                specialization="Medicine",
                joining_date=date.today(),
                consultation_fee="500.00",
                is_available=True,
            )
        response = self.client.get("/api/doctors/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 5)
