from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from tickets.models import Ticket, Categorie, LogActivite, Notification
from accounts.models import User

def require_admin(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin():
            messages.error(request, 'Accès administrateur requis.')
            return redirect('dashboard:index')
        return view_func(request, *args, **kwargs)
    return wrapper

def require_agent(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_agent():
            messages.error(request, 'Accès agent requis.')
            return redirect('dashboard:index')
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
def index(request):
    user = request.user
    if user.is_admin():
        return redirect('dashboard:admin')
    if user.is_agent():
        return redirect('dashboard:agent')
    # Dashboard utilisateur
    tickets = Ticket.objects.filter(createur=user)
    ctx = {
        'tickets_total': tickets.count(),
        'tickets_ouverts': tickets.filter(statut='ouvert').count(),
        'tickets_en_cours': tickets.filter(statut='en_cours').count(),
        'tickets_resolus': tickets.filter(statut='resolu').count(),
        'tickets_recents': tickets[:5],
        'notifications': Notification.objects.filter(destinataire=user, lu=False)[:5],
    }
    return render(request, 'dashboard/utilisateur.html', ctx)

@login_required
@require_agent
def dashboard_agent(request):
    user = request.user
    tickets_assignes = Ticket.objects.filter(assignee=user)
    tous_tickets = Ticket.objects.all()
    ctx = {
        'tickets_assignes': tickets_assignes[:10],
        'tickets_ouverts': tous_tickets.filter(statut='ouvert').count(),
        'tickets_en_cours': tous_tickets.filter(statut='en_cours').count(),
        'tickets_urgents': tous_tickets.filter(priorite='urgente', statut__in=['ouvert','en_cours']).count(),
        'mes_assignes': tickets_assignes.count(),
        'activite_recente': LogActivite.objects.all()[:10],
    }
    return render(request, 'dashboard/agent.html', ctx)

@login_required
@require_admin
def dashboard_admin(request):
    tous = Ticket.objects.all()
    utilisateurs = User.objects.all()
    ctx = {
        'total_tickets': tous.count(),
        'tickets_ouverts': tous.filter(statut='ouvert').count(),
        'tickets_en_cours': tous.filter(statut='en_cours').count(),
        'tickets_resolus': tous.filter(statut='resolu').count(),
        'total_utilisateurs': utilisateurs.filter(role='utilisateur').count(),
        'total_agents': utilisateurs.filter(role='agent').count(),
        'tickets_urgents': tous.filter(priorite='urgente', statut__in=['ouvert','en_cours']).count(),
        'activite_recente': LogActivite.objects.select_related('utilisateur','ticket')[:15],
        'tickets_recents': tous.select_related('createur','assignee')[:10],
        'top_agents': utilisateurs.filter(role__in=['agent','admin'])[:5],
    }
    return render(request, 'dashboard/admin.html', ctx)

@login_required
@require_admin
def gestion_utilisateurs(request):
    utilisateurs = User.objects.all().order_by('-date_joined')
    return render(request, 'dashboard/utilisateurs.html', {'utilisateurs': utilisateurs})

@login_required
@require_admin
def modifier_utilisateur(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user_obj.role = request.POST.get('role', user_obj.role)
        user_obj.is_active = request.POST.get('is_active') == 'on'
        user_obj.save()
        messages.success(request, 'Utilisateur modifié.')
    return redirect('dashboard:utilisateurs')

@login_required
@require_admin
def supprimer_utilisateur(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == 'POST' and user_obj != request.user:
        user_obj.delete()
        messages.success(request, 'Utilisateur supprimé.')
    return redirect('dashboard:utilisateurs')

@login_required
@require_admin
def gestion_categories(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        couleur = request.POST.get('couleur', '#6366f1')
        if nom:
            Categorie.objects.create(nom=nom, couleur=couleur)
            messages.success(request, 'Catégorie créée.')
    categories = Categorie.objects.all()
    return render(request, 'dashboard/categories.html', {'categories': categories})

@login_required
@require_admin
def api_stats(request):
    tous = Ticket.objects.all()
    return JsonResponse({
        'total': tous.count(),
        'ouvert': tous.filter(statut='ouvert').count(),
        'en_cours': tous.filter(statut='en_cours').count(),
        'resolu': tous.filter(statut='resolu').count(),
        'ferme': tous.filter(statut='ferme').count(),
        'urgent': tous.filter(priorite='urgente').count(),
    })

@login_required
def api_graphique(request):
    # Derniers 7 jours
    labels, data = [], []
    for i in range(6, -1, -1):
        jour = timezone.now().date() - timedelta(days=i)
        count = Ticket.objects.filter(created_at__date=jour).count()
        labels.append(jour.strftime('%d/%m'))
        data.append(count)
    return JsonResponse({'labels': labels, 'data': data})
