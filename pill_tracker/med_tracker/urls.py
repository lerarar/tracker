from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('take/<str:med_type>/', views.take_medication, name='take_medication'),
    path('api/toggle/', views.toggle_medication, name='toggle_medication'),
]