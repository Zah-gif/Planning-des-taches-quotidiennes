from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('auth/register/', views.register),
    path('auth/token/', views.CustomTokenView.as_view()),
    path('auth/token/refresh/', TokenRefreshView.as_view()),
    path('auth/me/', views.me),
    path('auth/change-password/', views.change_password),

    # Categories
    path('categories/', views.category_list),
    path('categories/<int:pk>/', views.category_detail),

    # Tasks
    path('tasks/', views.task_list),
    path('tasks/<int:pk>/', views.task_detail),
    path('tasks/<int:pk>/toggle/', views.task_toggle),

    # Habits
    path('habits/', views.habit_list),
    path('habits/<int:pk>/', views.habit_detail),
    path('habits/<int:pk>/toggle/', views.habit_toggle),

    # Stats
    path('stats/', views.stats),
    path('stats/detailed/', views.detailed_stats),
]
