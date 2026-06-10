from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('quiz/<int:quiz_id>/', views.take_quiz_view, name='take_quiz'),
    path('result/<int:result_id>/', views.result_view, name='result'),
    path('leaderboard/<int:quiz_id>/', views.leaderboard_view, name='leaderboard'),
]
