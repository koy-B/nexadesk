from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class FormulaireConnexion(AuthenticationForm):
    username = forms.CharField(label='Nom d\'utilisateur', widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Votre identifiant'}))
    password = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': '••••••••'}))

class FormulaireInscription(UserCreationForm):
    first_name = forms.CharField(label='Prénom', max_length=50, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Jean'}))
    last_name = forms.CharField(label='Nom', max_length=50, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Dupont'}))
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'jean@exemple.fr'}))
    username = forms.CharField(label='Identifiant', widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'jean.dupont'}))
    password1 = forms.CharField(label='Mot de passe', widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': '••••••••'}))
    password2 = forms.CharField(label='Confirmer', widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': '••••••••'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'password1', 'password2']

class FormulaireProfilUtilisateur(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'telephone', 'bio', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'telephone': forms.TextInput(attrs={'class': 'form-input'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
