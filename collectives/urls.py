from django.urls import path

from . import views

app_name = 'collectives'

urlpatterns = [
    path('', views.catalog, name='catalog'),
    path('collectives/<slug:slug>/', views.detail, name='detail'),
]
