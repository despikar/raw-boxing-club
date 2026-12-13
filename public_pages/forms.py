from django import forms
from club.models import ContactMessage


class ContactMessageForm(forms.ModelForm):
    # A multi line message field with a 2000 character limit
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={"rows": 6}),
    )

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Add Bootstrap styling to every generated form field.
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"