from django.urls import path
from . import views

app_name = 'tickets'
urlpatterns = [
    path('', views.liste_tickets, name='liste'),
    path('nouveau/', views.nouveau_ticket, name='nouveau'),
    path('<int:pk>/', views.detail_ticket, name='detail'),
    path('<int:pk>/modifier/', views.modifier_ticket, name='modifier'),
    path('<int:pk>/statut/', views.changer_statut, name='changer_statut'),
    path('<int:pk>/assigner/', views.assigner_ticket, name='assigner'),
    path('api/recherche/', views.api_recherche, name='api_recherche'),
]
