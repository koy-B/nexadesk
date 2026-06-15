#!/bin/bash
echo "=== NexaDesk — Installation ==="
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations accounts tickets
python manage.py migrate
python manage.py shell -c "
from accounts.models import User
from tickets.models import Categorie, Ticket, Message
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin','admin@nexadesk.fr','admin123')
    admin.role='admin'; admin.first_name='Super'; admin.last_name='Admin'; admin.save()
    agent = User.objects.create_user('agent1','agent@nexadesk.fr','agent123')
    agent.role='agent'; agent.first_name='Marie'; agent.last_name='Dupont'; agent.save()
    user = User.objects.create_user('user1','user@nexadesk.fr','user123')
    user.role='utilisateur'; user.first_name='Jean'; user.last_name='Martin'; user.save()
    cats = [Categorie.objects.create(nom=n,couleur=c) for n,c in [('Bug','#ef4444'),('Question','#3b82f6'),('Amélioration','#8b5cf6'),('Facturation','#f59e0b'),('Technique','#10b981')]]
    for i,(titre,desc,prio,statut,cat) in enumerate([
        ('Erreur 500 sur la page accueil','L application retourne une erreur 500 sur mobile.','urgente','ouvert',cats[0]),
        ('Comment exporter mes données ?','Je voudrais exporter mes données en CSV.','faible','ouvert',cats[1]),
        ('Performances dashboard lentes','Le dashboard met plus de 5 secondes à charger.','moyenne','en_cours',cats[2]),
        ('Facture mars incorrecte','Ma facture affiche 250€ au lieu de 200€.','elevee','en_cours',cats[3]),
        ('Intégration API impossible','L endpoint /api/v2/orders retourne 401.','urgente','resolu',cats[4]),
    ]):
        t = Ticket.objects.create(titre=titre,description=desc,priorite=prio,statut=statut,categorie=cat,createur=user,assignee=agent if statut in ('en_cours','resolu') else None)
        Message.objects.create(ticket=t,auteur=agent,contenu='Bonjour, nous avons bien reçu votre ticket et allons l examiner rapidement.')
    print('Données de démonstration créées !')
    print('Admin: admin / admin123')
    print('Agent: agent1 / agent123')
    print('User: user1 / user123')
else:
    print('Données déjà présentes.')
"
echo ""
echo "=== Installation terminée ==="
echo "Lancez le serveur avec : python manage.py runserver"
echo "Puis ouvrez : http://127.0.0.1:8000"
