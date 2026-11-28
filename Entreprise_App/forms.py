
from django import forms
from .models import Entreprise,utilisateur
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model



class EntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        fields = [
            'raison_sociale',
            'matricule_fiscale',
            'Type_entrprise',
            'adresse',
            'gerant',
        ]

        widgets = {
            'adresse': forms.Textarea(attrs={'rows': 3}),
        }


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = utilisateur
        fields = UserCreationForm.Meta.fields + ('email', 'telephone', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].choices = [
            choice for choice in self.fields['role'].choices
            if choice[0] != 'admin'
        ]

Utilisateur = get_user_model()


class ProfilForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['username', 'email', 'telephone']