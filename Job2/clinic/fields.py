import re
from django import forms
from django.core.exceptions import ValidationError


class PhoneNumberField(forms.CharField):
    """A reusable phone field; accepts digits, spaces, +, hyphens and brackets."""
    default_error_messages = {"invalid": "Enter a valid phone number (7-15 digits)."}

    def validate(self, value):
        super().validate(value)
        digits = re.sub(r"\D", "", value or "")
        if not 7 <= len(digits) <= 15 or not re.fullmatch(r"[+0-9() -]+", value or ""):
            raise ValidationError(self.error_messages["invalid"], code="invalid")
