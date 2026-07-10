from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('edit/', views.edit_profile_view, name='edit_profile'),
    path('people/', views.user_list_view, name='user_list'),
    path('<str:username>/follow/', views.toggle_follow, name='toggle_follow'),  # AJAX POST
    path('<str:username>/', views.profile_view, name='profile'),
]
