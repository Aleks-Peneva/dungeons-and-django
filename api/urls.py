from django.urls import path
from .views import (
    CharacterListCreateAPIView,
    CharacterDetailAPIView,
    QuestListCreateAPIView,
    QuestDetailAPIView,
    GameSessionListAPIView
)

urlpatterns = [
    path('characters/', CharacterListCreateAPIView.as_view(), name='api-character-list'),
    path('characters/<int:pk>', CharacterDetailAPIView.as_view(), name='api-character-detail'),
    path('quests/', QuestListCreateAPIView.as_view(), name='api-quest-list'),
    path('quests/<int:pk>', QuestDetailAPIView.as_view(), name='api-quest-detail'),
    path('sessions/', GameSessionListAPIView.as_view(), name='api-session-list'),
]