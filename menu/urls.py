from django.urls import path
from . import views

urlpatterns = [
    path("", views.dish_list, name="home"),
    path("menu/", views.dish_list, name="dish_list"),
    path("dish/<int:pk>/", views.dish_detail, name="dish_detail"),
    path("category/add/", views.category_create, name="category_create"),
    path("dish/add/", views.dish_create, name="dish_create"),
    path("dish/<int:pk>/edit/", views.dish_edit, name="dish_edit"),
    path("dish/<int:pk>/delete/", views.dish_delete, name="dish_delete"),
]