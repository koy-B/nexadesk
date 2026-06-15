from django import forms
from .models import Ticket, Message, Categorie, Tag

class FormulaireTicket(forms.ModelForm):
    tags_input = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'bug, urgent, frontend...', 'id': 'tags-input'}))

    class Meta:
        model = Ticket
        fields = ['titre', 'description', 'priorite', 'categorie']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Décrivez brièvement le problème'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 5, 'placeholder': 'Détaillez votre problème...'}),
            'priorite': forms.Select(attrs={'class': 'form-select'}),
            'categorie': forms.Select(attrs={'class': 'form-select'}),
        }

class FormulaireMessage(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['contenu', 'est_note_interne']
        widgets = {
            'contenu': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Répondre...', 'id': 'message-contenu'}),
            'est_note_interne': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }

class FormulaireFiltre(forms.Form):
    recherche = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Rechercher...'}))
    statut = forms.ChoiceField(required=False, choices=[('', 'Tous les statuts')] + Ticket.STATUTS)
    priorite = forms.ChoiceField(required=False, choices=[('', 'Toutes les priorités')] + Ticket.PRIORITES)
    categorie = forms.ModelChoiceField(required=False, queryset=Categorie.objects.all(), empty_label='Toutes les catégories')
