from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Ticket, Message, Categorie, Notification, LogActivite, PieceJointe
from .forms import FormulaireTicket, FormulaireMessage, FormulaireFiltre
from accounts.models import User

def creer_notification(destinataire, type_notif, titre, message_texte, ticket=None):
    if destinataire:
        Notification.objects.create(destinataire=destinataire, type=type_notif, titre=titre, message=message_texte, ticket=ticket)

def log_activite(utilisateur, action, ticket=None, details=''):
    LogActivite.objects.create(utilisateur=utilisateur, action=action, ticket=ticket, details=details)

@login_required
def liste_tickets(request):
    form = FormulaireFiltre(request.GET)
    tickets = Ticket.objects.select_related('createur', 'assignee', 'categorie')
    
    if not request.user.is_agent():
        tickets = tickets.filter(createur=request.user)

    if form.is_valid():
        if form.cleaned_data.get('recherche'):
            q = form.cleaned_data['recherche']
            tickets = tickets.filter(Q(titre__icontains=q) | Q(description__icontains=q))
        if form.cleaned_data.get('statut'):
            tickets = tickets.filter(statut=form.cleaned_data['statut'])
        if form.cleaned_data.get('priorite'):
            tickets = tickets.filter(priorite=form.cleaned_data['priorite'])
        if form.cleaned_data.get('categorie'):
            tickets = tickets.filter(categorie=form.cleaned_data['categorie'])

    ctx = {
        'tickets': tickets[:50],
        'form': form,
        'total': tickets.count(),
        'stats': {
            'ouvert': tickets.filter(statut='ouvert').count(),
            'en_cours': tickets.filter(statut='en_cours').count(),
            'resolu': tickets.filter(statut='resolu').count(),
        }
    }
    return render(request, 'tickets/liste.html', ctx)

@login_required
def nouveau_ticket(request):
    if request.method == 'POST':
        form = FormulaireTicket(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.createur = request.user
            ticket.save()
            # Gestion tags
            tags_input = request.POST.get('tags_input', '')
            if tags_input:
                from .models import Tag
                for tag_nom in [t.strip() for t in tags_input.split(',') if t.strip()]:
                    tag, _ = Tag.objects.get_or_create(nom=tag_nom.lower())
                    ticket.tags.add(tag)
            # Pièces jointes
            for f in request.FILES.getlist('fichiers'):
                PieceJointe.objects.create(ticket=ticket, fichier=f, nom_original=f.name, taille=f.size, uploaded_by=request.user)
            log_activite(request.user, f'Ticket créé: {ticket.titre}', ticket)
            # Notifier les agents
            agents = User.objects.filter(role__in=['agent', 'admin'])
            for agent in agents:
                creer_notification(agent, 'ticket_nouveau', f'Nouveau ticket #{ticket.id}', ticket.titre, ticket)
            messages.success(request, f'Ticket #{ticket.id} créé avec succès !')
            return redirect('tickets:detail', pk=ticket.pk)
    else:
        form = FormulaireTicket()
    return render(request, 'tickets/nouveau.html', {'form': form})

@login_required
def detail_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not request.user.is_agent() and ticket.createur != request.user:
        messages.error(request, 'Accès refusé.')
        return redirect('tickets:liste')
    
    form_msg = FormulaireMessage()
    if request.method == 'POST':
        form_msg = FormulaireMessage(request.POST)
        if form_msg.is_valid():
            msg = form_msg.save(commit=False)
            msg.ticket = ticket
            msg.auteur = request.user
            if not request.user.is_agent():
                msg.est_note_interne = False
            msg.save()
            # Pièces jointes message
            for f in request.FILES.getlist('fichiers'):
                PieceJointe.objects.create(ticket=ticket, fichier=f, nom_original=f.name, taille=f.size, uploaded_by=request.user)
            if ticket.statut == 'ouvert' and request.user.is_agent():
                ticket.statut = 'en_cours'
                ticket.save()
            # Notifications
            if ticket.createur != request.user:
                creer_notification(ticket.createur, 'nouveau_message', f'Nouveau message sur #{ticket.id}', msg.contenu[:100], ticket)
            if ticket.assignee and ticket.assignee != request.user:
                creer_notification(ticket.assignee, 'nouveau_message', f'Nouveau message sur #{ticket.id}', msg.contenu[:100], ticket)
            log_activite(request.user, f'Message ajouté au ticket #{ticket.id}', ticket)
            messages.success(request, 'Message envoyé.')
            return redirect('tickets:detail', pk=pk)

    agents = User.objects.filter(role__in=['agent', 'admin']) if request.user.is_agent() else None
    ctx = {'ticket': ticket, 'form_msg': form_msg, 'agents': agents, 'messages_ticket': ticket.messages.all()}
    return render(request, 'tickets/detail.html', ctx)

@login_required
def modifier_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if ticket.createur != request.user and not request.user.is_agent():
        messages.error(request, 'Accès refusé.')
        return redirect('tickets:liste')
    if request.method == 'POST':
        form = FormulaireTicket(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            log_activite(request.user, f'Ticket #{ticket.id} modifié', ticket)
            messages.success(request, 'Ticket modifié.')
            return redirect('tickets:detail', pk=pk)
    else:
        form = FormulaireTicket(instance=ticket)
    return render(request, 'tickets/modifier.html', {'form': form, 'ticket': ticket})

@login_required
@require_POST
def changer_statut(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not request.user.is_agent():
        return JsonResponse({'error': 'Accès refusé'}, status=403)
    nouveau_statut = request.POST.get('statut')
    if nouveau_statut in dict(Ticket.STATUTS):
        ancien = ticket.statut
        ticket.statut = nouveau_statut
        if nouveau_statut == 'resolu':
            ticket.resolu_at = timezone.now()
        ticket.save()
        creer_notification(ticket.createur, 'statut_change', f'Statut ticket #{ticket.id} modifié', f'{ancien} → {nouveau_statut}', ticket)
        log_activite(request.user, f'Statut ticket #{ticket.id}: {ancien}→{nouveau_statut}', ticket)
        return JsonResponse({'success': True, 'statut': ticket.statut})
    return JsonResponse({'error': 'Statut invalide'}, status=400)

@login_required
@require_POST
def assigner_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not request.user.is_agent():
        return JsonResponse({'error': 'Accès refusé'}, status=403)
    agent_id = request.POST.get('agent_id')
    try:
        agent = User.objects.get(pk=agent_id, role__in=['agent', 'admin'])
        ticket.assignee = agent
        ticket.save()
        creer_notification(agent, 'ticket_assigne', f'Ticket #{ticket.id} assigné', ticket.titre, ticket)
        log_activite(request.user, f'Ticket #{ticket.id} assigné à {agent.username}', ticket)
        return JsonResponse({'success': True})
    except User.DoesNotExist:
        return JsonResponse({'error': 'Agent introuvable'}, status=404)

@login_required
def api_recherche(request):
    q = request.GET.get('q', '')
    tickets = Ticket.objects.filter(Q(titre__icontains=q) | Q(description__icontains=q))
    if not request.user.is_agent():
        tickets = tickets.filter(createur=request.user)
    data = [{'id': t.id, 'titre': t.titre, 'statut': t.statut, 'priorite': t.priorite} for t in tickets[:10]]
    return JsonResponse({'tickets': data})
