from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class InscriptionForm(UserCreationForm):
    ROLE_CHOICES = (
        ('etudiant', 'Étudiant'),
        ('entreprise', 'Entreprise'),
        ('responsable', 'Responsable')
    )

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.RadioSelect,
        label="Je suis"
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2", "role")
