from django.shortcuts import render
from rest_framework import generics, permissions

from api.permissions import IsOwnerOrDungeonMasterOrReadOnly, IsDungeonMasterOrReadOnly
from api.serializers import PlayerCharacterSerializer, QuestSerializer, GameSessionSerializer
from character.models import PlayerCharacter
from chronicles.models import GameSession
from quest.models import Quest


class CharacterListCreateAPIView(generics.ListCreateAPIView):
    # queryset = PlayerCharacter.objects.select_related('owner').all()
    queryset = PlayerCharacter.objects.select_related('owner').prefetch_related('inventory').all()
    serializer_class = PlayerCharacterSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class CharacterDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    # queryset = PlayerCharacter.objects.select_related('owner').all()
    queryset = PlayerCharacter.objects.select_related('owner').prefetch_related('inventory').all()
    serializer_class = PlayerCharacterSerializer
    permission_classes = [IsOwnerOrDungeonMasterOrReadOnly]

class QuestListCreateAPIView(generics.ListCreateAPIView):
    queryset = Quest.objects.select_related('created_by').prefetch_related('involved_characters').all()
    serializer_class = QuestSerializer
    permission_classes = [IsDungeonMasterOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class QuestDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Quest.objects.select_related('created_by').prefetch_related('involved_characters').all()
    serializer_class = QuestSerializer
    # permission_classes = [IsDungeonMasterOrReadOnly]
    permission_classes = [IsOwnerOrDungeonMasterOrReadOnly]

class GameSessionListAPIView(generics.ListAPIView):
    # queryset = GameSession.objects.all()
    queryset = GameSession.objects.select_related('dungeon_master','featured_quest').all()
    serializer_class = GameSessionSerializer
    permission_classes = [permissions.AllowAny]

