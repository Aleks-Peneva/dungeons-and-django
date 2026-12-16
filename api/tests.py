from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from character.models import PlayerCharacter

GuildUser = get_user_model()

class RestApiTest(APITestCase):
    def setUp(self):
        self.player = GuildUser.objects.create_user(email='player1@guild.org', password='Password123!')
        self.other_user = GuildUser.objects.create_user(email='player2@guild.org', password='Password123!')
        self.dm_user = GuildUser.objects.create_user(email='dm@guild.org', password='Password123!')
        dm_group, _ = Group.objects.get_or_create(name='DungeonMasters')
        self.dm_user.groups.add(dm_group)

        self.character = PlayerCharacter.objects.create(
            name='Dread',
            player_name='Em',
            character_class='ROGUE',
            level=7,
            alive=True,
            owner=self.player,
        )

    def test_public_can_list_characters_via_api_call(self):
        response = self.client.get(reverse('api-character-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'],'Dread')

    def test_only_dm_can_create_quest_via_api_call(self):
        # response = self.client.get(reverse('api-quest-list'))
        url = reverse('api-quest-list')
        payload = {
            'title': 'Trial at the Cerulean Palace',
            'location': 'Cerulean Palace',
            'awarding_XP': 3000,
            'status': 'DISCOVERED',
            'summary': 'Defend your honour at the trial and escape imprisonment.',
        }
        self.client.force_authenticate(user=self.player)
        self.assertEqual(self.client.post(url, data=payload).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.dm_user)
        self.assertEqual(self.client.post(url, data=payload).status_code, status.HTTP_201_CREATED)

    def test_non_owner_cannot_delete_character_via_api_call(self):
        # url = reverse('api-quest-list')
        self.client.force_authenticate(user=self.other_user)
        url = reverse('api-character-detail',kwargs={'pk':self.character.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_cannot_create_character_via_api_call(self):
        response = self.client.post(reverse('api-character-list'),{
            'name': 'Shadowy Guy',
            'player_name': 'Edgelord',
            'character_class': 'ROGUE',
            'level': 20,
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)