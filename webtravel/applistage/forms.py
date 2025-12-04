from django import forms
from django.forms import ModelForm
from applistage.models import Offre


class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        fields = ['Organisme', 'NomContact', 'PrenomContact', 'MailContact', 'Titre', 'Description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            field.widget.attrs["class"] = "apple-input"
            # Retire la classe form-control si elle existe
            if "class" in field.widget.attrs:
                field.widget.attrs["class"] = field.widget.attrs["class"].replace("form-control", "")
