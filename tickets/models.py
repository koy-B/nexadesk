from django.db import models
from django.conf import settings

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    couleur = models.CharField(max_length=7, default='#6366f1')
    icone = models.CharField(max_length=50, default='tag')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = 'Catégorie'
        ordering = ['nom']

class Tag(models.Model):
    nom = models.CharField(max_length=50, unique=True)
    couleur = models.CharField(max_length=7, default='#8b5cf6')

    def __str__(self):
        return self.nom

class Ticket(models.Model):
    STATUTS = [
        ('ouvert', 'Ouvert'),
        ('en_cours', 'En cours'),
        ('resolu', 'Résolu'),
        ('ferme', 'Fermé'),
    ]
    PRIORITES = [
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('elevee', 'Élevée'),
        ('urgente', 'Urgente'),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUTS, default='ouvert')
    priorite = models.CharField(max_length=20, choices=PRIORITES, default='moyenne')
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.ManyToManyField(Tag, blank=True)
    createur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tickets_crees')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets_assignes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolu_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"#{self.id} - {self.titre}"

    def get_priorite_color(self):
        colors = {'faible': 'text-emerald-400', 'moyenne': 'text-amber-400', 'elevee': 'text-orange-400', 'urgente': 'text-red-400'}
        return colors.get(self.priorite, 'text-gray-400')

    def get_statut_color(self):
        colors = {'ouvert': 'text-blue-400', 'en_cours': 'text-purple-400', 'resolu': 'text-emerald-400', 'ferme': 'text-gray-400'}
        return colors.get(self.statut, 'text-gray-400')

    class Meta:
        ordering = ['-created_at']

class Message(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='messages')
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    contenu = models.TextField()
    est_note_interne = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message de {self.auteur} sur #{self.ticket.id}"

    class Meta:
        ordering = ['created_at']

class PieceJointe(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='pieces_jointes')
    fichier = models.FileField(upload_to='pieces_jointes/')
    nom_original = models.CharField(max_length=255)
    taille = models.IntegerField(default=0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom_original

class Notification(models.Model):
    TYPES = [
        ('ticket_nouveau', 'Nouveau ticket'),
        ('ticket_assigne', 'Ticket assigné'),
        ('nouveau_message', 'Nouveau message'),
        ('statut_change', 'Statut modifié'),
    ]
    destinataire = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=30, choices=TYPES)
    titre = models.CharField(max_length=200)
    message = models.TextField()
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, null=True, blank=True)
    lu = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

class LogActivite(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    ticket = models.ForeignKey(Ticket, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
