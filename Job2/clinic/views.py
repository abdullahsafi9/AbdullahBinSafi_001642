from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .dao import AppointmentRequestDAO
from .forms import PatientRegistrationForm, PatientProfileUpdateForm, DoctorForm, AppointmentRequestForm
from .models import Doctor, AppointmentRequest, PatientProfile


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only authenticated users with is_staff=True can access the view."""
    def test_func(self):
        return self.request.user.is_staff


class HomeView(ListView):
    model = Doctor
    template_name = "clinic/home.html"
    context_object_name = "doctors"

    def get_queryset(self):
        return Doctor.available_doctors.select_related("department")


class PatientRegisterView(View):
    template_name = "clinic/register.html"

    def get(self, request):
        return render(request, self.template_name, {"form": PatientRegistrationForm()})

    def post(self, request):
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful. Welcome to Green Life Clinic.")
            return redirect("home")
        return render(request, self.template_name, {"form": form})


class PatientLoginView(LoginView):
    template_name = "clinic/login.html"
    redirect_authenticated_user = True


class PatientLogoutView(LogoutView):
    http_method_names = ["post", "options"]


class ProfileUpdateView(LoginRequiredMixin, View):
    template_name = "clinic/profile.html"

    def get(self, request):
        profile = get_object_or_404(PatientProfile, user=request.user)
        return render(request, self.template_name, {"form": PatientProfileUpdateForm(instance=profile)})

    def post(self, request):
        profile = request.user.patient_profile
        form = PatientProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your phone and address were updated.")
            return redirect("home")
        return render(request, self.template_name, {"form": form})


class StaffDoctorListView(StaffRequiredMixin, ListView):
    model = Doctor
    template_name = "clinic/staff_doctor_list.html"
    context_object_name = "doctors"
    queryset = Doctor.objects.select_related("department").all()


class StaffDoctorCreateView(StaffRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "clinic/doctor_form.html"
    success_url = reverse_lazy("staff_doctors")


class StaffDoctorUpdateView(StaffRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "clinic/doctor_form.html"
    success_url = reverse_lazy("staff_doctors")


class StaffDoctorDeleteView(StaffRequiredMixin, DeleteView):
    model = Doctor
    template_name = "clinic/doctor_confirm_delete.html"
    success_url = reverse_lazy("staff_doctors")


class AppointmentCreateView(LoginRequiredMixin, View):
    template_name = "clinic/appointment_form.html"

    def get(self, request):
        if not hasattr(request.user, "patient_profile"):
            messages.error(request, "Only registered patients can request appointments.")
            return redirect("home")
        return render(request, self.template_name, {"form": AppointmentRequestForm()})

    def post(self, request):
        if not hasattr(request.user, "patient_profile"):
            messages.error(request, "Only registered patients can request appointments.")
            return redirect("home")
        form = AppointmentRequestForm(request.POST)
        form.patient = request.user
        if form.is_valid():
            AppointmentRequestDAO.create(
                patient=request.user,
                doctor=form.cleaned_data["doctor"],
                appointment_date=form.cleaned_data["appointment_date"],
                problem=form.cleaned_data["problem"],
            )
            messages.success(request, "Appointment request submitted. Staff will review it.")
            return redirect("my_appointments")
        return render(request, self.template_name, {"form": form})


class MyAppointmentsView(LoginRequiredMixin, ListView):
    template_name = "clinic/my_appointments.html"
    context_object_name = "appointments"

    def get_queryset(self):
        return AppointmentRequestDAO.list_for_patient(self.request.user)


class StaffAppointmentListView(StaffRequiredMixin, ListView):
    template_name = "clinic/staff_appointments.html"
    context_object_name = "appointments"

    def get_queryset(self):
        return AppointmentRequestDAO.list_all()


class AppointmentDecisionView(StaffRequiredMixin, View):
    def post(self, request, pk, decision):
        appointment = get_object_or_404(AppointmentRequest, pk=pk)
        if decision not in [AppointmentRequest.Status.APPROVED, AppointmentRequest.Status.REJECTED]:
            messages.error(request, "Invalid appointment decision.")
        else:
            AppointmentRequestDAO.update(appointment, status=decision)
            messages.success(request, f"Appointment marked {decision.lower()}.")
        return redirect("staff_appointments")
