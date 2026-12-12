from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .fields import PhoneNumberField
from .models import AppointmentRequest, Doctor, PatientProfile
from .widgets import ConfigurableTextInput

User = get_user_model()


class PatientRegistrationForm(UserCreationForm):
    email = forms.EmailField()
    phone = PhoneNumberField()
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        settings = {
            "username": ("Username", "Choose a unique username.", "username", "Enter username"),
            "first_name": ("First name", "Your given name.", "first_name", "First name"),
            "last_name": ("Last name", "Your family name.", "last_name", "Last name"),
            "email": ("Email address", "Use an email address you can access.", "email", "name@example.com"),
            "password1": ("Password", "Use at least 8 characters.", "password", "Create password"),
            "password2": ("Confirm password", "Enter the same password again.", "password", "Confirm password"),
        }
        for field_name, (label, help_text, css, placeholder) in settings.items():
            field = self.fields[field_name]
            field.label = label
            field.help_text = help_text
            field.widget.attrs.update({"class": "form-control", "placeholder": placeholder})
        self.fields["phone"].initial = "+880"
        self.fields["phone"].label = "Phone number"
        self.fields["phone"].help_text = "Include your country code if needed."
        self.fields["phone"].widget = ConfigurableTextInput("e.g. +8801712345678")
        self.fields["address"].label = "Address"
        self.fields["address"].help_text = "Your current residential address."
        self.fields["address"].widget.attrs.update({"class": "form-control", "placeholder": "Enter address"})

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            PatientProfile.objects.create(
                user=user,
                phone=self.cleaned_data["phone"],
                address=self.cleaned_data["address"],
            )
        return user


class PatientProfileUpdateForm(forms.ModelForm):
    """Partial form: deliberately exposes only phone and address."""
    phone = PhoneNumberField(widget=ConfigurableTextInput("Phone number"))

    class Meta:
        model = PatientProfile
        fields = ["phone", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3, "class": "form-control"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].widget.attrs.update({"class": "form-control"})
        self.fields["address"].widget.attrs.update({"class": "form-control"})


class DoctorForm(forms.ModelForm):
    joining_date = forms.DateField(input_formats=["%Y-%m-%d"], widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}, format="%Y-%m-%d"))

    class Meta:
        model = Doctor
        fields = ["name", "department", "specialization", "joining_date", "consultation_fee", "is_available"]
        widgets = {
            "name": ConfigurableTextInput("Doctor full name", maxlength=120),
            "department": forms.Select(attrs={"class": "form-select"}),
            "specialization": forms.Select(attrs={"class": "form-select"}),
            "consultation_fee": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        input_formats = ["%Y-%m-%d"]


class AppointmentRequestForm(forms.ModelForm):
    appointment_date = forms.DateField(input_formats=["%Y-%m-%d"], widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}, format="%Y-%m-%d"))

    class Meta:
        model = AppointmentRequest
        fields = ["doctor", "appointment_date", "problem"]
        widgets = {
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "problem": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe your problem"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["doctor"].queryset = Doctor.available_doctors.select_related("department")

    def clean_appointment_date(self):
        date = self.cleaned_data["appointment_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Appointment date cannot be in the past.")
        return date

    def clean(self):
        cleaned = super().clean()
        doctor = cleaned.get("doctor")
        date = cleaned.get("appointment_date")
        patient = getattr(self, "patient", None)
        if doctor and date and patient:
            duplicate = AppointmentRequest.objects.filter(patient=patient, doctor=doctor, appointment_date=date)
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise forms.ValidationError("You already requested this doctor on this date.")
        return cleaned
