from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('presentation/', views.presentation, name='presentation'),
    path('coordinateurs/', views.coordinateurs, name='coordinateurs'),
    path('epreuves/', views.epreuves, name='epreuves'),
    path('laureats/', views.laureats, name='laureats'),
    path('contact/', views.contact, name='contact'),
    path('blog/', views.blog_liste, name='blog_liste'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
]