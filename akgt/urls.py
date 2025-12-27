from django.urls import path
from . import views

app_name = 'akgt'

urlpatterns = [
    path('', views.dashboard, name='akgt-dashboard'),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_add, name="category_add"),
    path("categories/<int:pk>/", views.category_view, name="category_view"),
    path("categories/<int:pk>/update/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),


    path("companies/", views.company_list, name="company_list"),
    path("companies/add/", views.company_add, name="company_add"),
    path("companies/<int:pk>/", views.company_view, name="company_view"),
    path("companies/<int:pk>/update/", views.company_update, name="company_update"),
    path("companies/<int:pk>/delete/", views.company_delete, name="company_delete"),
]