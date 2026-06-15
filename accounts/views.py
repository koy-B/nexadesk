from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .forms import FormulaireConnexion, FormulaireInscription, FormulaireProfilUtilisateur
from .models import User
from tickets.models import Notification

def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    if request.method == 'POST':
        form = FormulaireConnexion(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
            return redirect(request.GET.get('next', 'dashboard:index'))
        else:
            messages.error(request, 'Identifiants incorrects.')
    else:
        form = FormulaireConnexion()
    return render(request, 'accounts/connexion.html', {'form': form})

def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    if request.method == 'POST':
        form = FormulaireInscription(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès !')
            return redirect('dashboard:index')
    else:
        form = FormulaireInscription()
    return render(request, 'accounts/inscription.html', {'form': form})

def deconnexion(request):
    logout(request)
    return redirect('accounts:connexion')

@login_required
def profil(request):
    if request.method == 'POST':
        form = FormulaireProfilUtilisateur(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour.')
            return redirect('accounts:profil')
    else:
        form = FormulaireProfilUtilisateur(instance=request.user)
    return render(request, 'accounts/profil.html', {'form': form})

@login_required
def api_notifications(request):
    notifs = Notification.objects.filter(destinataire=request.user, lu=False).order_by('-created_at')[:10]
    data = [{
        'id': n.id, 'type': n.type, 'titre': n.titre, 'message': n.message,
        'ticket_id': n.ticket_id, 'created_at': n.created_at.strftime('%d/%m/%Y %H:%M')
    } for n in notifs]
    return JsonResponse({'notifications': data, 'count': notifs.count()})

@login_required
@require_POST
def marquer_notifications_lues(request):
    Notification.objects.filter(destinataire=request.user, lu=False).update(lu=True)
    return JsonResponse({'success': True})
