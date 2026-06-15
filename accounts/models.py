from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLES = [
        ('utilisateur', 'Utilisateur'),
        ('agent', 'Agent'),
        ('admin', 'Administrateur'),
    ]
    role = models.CharField(max_length=20, choices=ROLES, default='utilisateur')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_admin(self):
        return self.role == 'admin'

    def is_agent(self):
        return self.role in ('agent', 'admin')

    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return None

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"
