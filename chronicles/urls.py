from django.urls import path
from .views import (
    GameSessionCreateView,
    GameSessionUpdateForm,
    GameSessionDeleteView,
    GameSessionListView,
    GameSessionDetailView, GameSessionUpdateView
)

urlpatterns = [
    path('', GameSessionListView.as_view(), name='session-list'),
    path('new/', GameSessionCreateView.as_view(), name='session-create'),
    path('<int:pk>/', GameSessionDetailView.as_view(), name='session-detail'),
    path('<int:pk>/edit/', GameSessionUpdateView.as_view(), name='session-edit'),
    path('<int:pk>/delete/', GameSessionDeleteView.as_view(), name='session-delete'),
]