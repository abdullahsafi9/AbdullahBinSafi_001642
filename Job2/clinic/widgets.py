from django import forms


class ConfigurableTextInput(forms.TextInput):
    """Custom widget with configurable placeholder, CSS class and max length."""
    def __init__(self, placeholder="", css_class="form-control", maxlength=None, attrs=None):
        custom_attrs = {"class": css_class}
        if placeholder:
            custom_attrs["placeholder"] = placeholder
        if maxlength:
            custom_attrs["maxlength"] = maxlength
        if attrs:
            custom_attrs.update(attrs)
        super().__init__(attrs=custom_attrs)
