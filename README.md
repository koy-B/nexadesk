# NexaDesk — Plateforme Help Desk Premium

> Plateforme de support client futuriste, professionnelle et modulaire développée avec Django + TailwindCSS.

## Installation rapide

```bash
# 1. Environnement virtuel
python -m venv venv && source venv/bin/activate

# 2. Dépendances
pip install django pillow

# 3. Migrations
python manage.py makemigrations accounts tickets
python manage.py migrate

# 4. Données de démo
python manage.py shell -c "
from accounts.models import User
from tickets.models import Categorie, Ticket, Message

admin = User.objects.create_superuser('admin','admin@nexadesk.fr','admin123')
admin.role='admin'; admin.first_name='Super'; admin.last_name='Admin'; admin.save()

agent = User.objects.create_user('agent1','agent@nexadesk.fr','agent123')
agent.role='agent'; agent.first_name='Marie'; agent.last_name='Dupont'; agent.save()

user = User.objects.create_user('user1','user@nexadesk.fr','user123')
user.role='utilisateur'; user.first_name='Jean'; user.last_name='Martin'; user.save()

cats = [Categorie.objects.create(nom=n,couleur=c) for n,c in [('Bug','#ef4444'),('Question','#3b82f6'),('Amélioration','#8b5cf6')]]
print('OK')
"

# 5. Lancer
python manage.py runserver
```

Ouvrir : **http://127.0.0.1:8000**

## Comptes de démonstration

| Rôle | Identifiant | Mot de passe |
|------|-------------|--------------|
| Admin | admin | admin123 |
| Agent | agent1 | agent123 |
| User | user1 | user123 |

## Structure

```
nexadesk/
├── helpdesk/          # Config Django
├── accounts/          # Auth & profils (rôles)
├── tickets/           # Tickets, messages, notifications
├── dashboard/         # Dashboards user/agent/admin
├── templates/         # HTML (base, layout, sidebar)
│   ├── base.html
│   ├── layout.html
│   ├── partials/sidebar.html
│   ├── accounts/
│   ├── tickets/
│   └── dashboard/
├── static/
├── media/
└── db.sqlite3
```

## Fonctionnalités

- **Auth** : Connexion, inscription, 3 rôles, profils
- **Tickets** : CRUD, priorités, statuts, tags, pièces jointes
- **Messagerie** : Conversations par ticket, notes internes agents
- **Notifications** : Polling AJAX, toasts visuels
- **Admin** : Gestion utilisateurs, catégories, stats, graphiques
- **Sécurité** : CSRF, contrôle d'accès, isolation données

## Commandes utiles

```bash
# Shell Django
python manage.py shell

# Changer le rôle d'un utilisateur
python manage.py shell -c "
from accounts.models import User
u = User.objects.get(username='monuser')
u.role = 'agent'  # utilisateur | agent | admin
u.save()
"

# Reset DB
rm db.sqlite3 && python manage.py makemigrations accounts tickets && python manage.py migrate
```

## Stack

- **Backend** : Python / Django 4.x
- **DB** : SQLite (dev) / PostgreSQL (prod)
- **Frontend** : HTML5 + TailwindCSS CDN + Alpine.js
- **Charts** : Chart.js
- **Icons** : Font Awesome 6
- **Fonts** : Syne (Google Fonts)
