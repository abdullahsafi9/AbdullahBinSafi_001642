from django import forms

class EnquiryForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        label="Your name",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter your full name",
        }),
    )
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "name@example.com",
        }),
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        label="Phone number",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Your phone number (optional)",
        }),
    )
    message = forms.CharField(
        min_length=10,
        label="Your enquiry",
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 5,
            "placeholder": "Write your enquiry (at least 10 characters)",
        }),
    )

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Name must contain at least 2 characters.")
        return name

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return message
