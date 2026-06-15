from django.urls import path
from . import views

app_name = 'dashboard'
urlpatterns = [
    path('', views.index, name='index'),
    path('agent/', views.dashboard_agent, name='agent'),
    path('admin/', views.dashboard_admin, name='admin'),
    path('admin/utilisateurs/', views.gestion_utilisateurs, name='utilisateurs'),
    path('admin/utilisateurs/<int:pk>/modifier/', views.modifier_utilisateur, name='modifier_utilisateur'),
    path('admin/utilisateurs/<int:pk>/supprimer/', views.supprimer_utilisateur, name='supprimer_utilisateur'),
    path('admin/categories/', views.gestion_categories, name='categories'),
    path('api/stats/', views.api_stats, name='api_stats'),
    path('api/graphique/', views.api_graphique, name='api_graphique'),
]
