from django.urls import path
from . import views

app_name = 'akgt'

urlpatterns = [
    path('', views.dashboard, name='akgt-dashboard'),
]