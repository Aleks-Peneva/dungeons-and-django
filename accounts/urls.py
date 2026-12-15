from django.urls import path
from .views import (
    GuildRegisterView,
    GuildLoginView,
    GuildLogoutView,
    ProfileDetailView,
    ProfileUpdateView,
)

urlpatterns = [
    path('register/', GuildRegisterView.as_view(), name='register'),
    path('login/', GuildLoginView.as_view(), name='login'),
    path('logout/', GuildLogoutView.as_view(), name='logout'),
    path('profile/', ProfileDetailView.as_view(), name='profile-detail'),
    path('profile/edit/', ProfileUpdateView.as_view(), name='profile-edit'),
]
