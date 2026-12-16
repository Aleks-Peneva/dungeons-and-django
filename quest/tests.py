from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from character.models import PlayerCharacter
from quest.forms import QuestForm

GuildUser = get_user_model()

class QuestTest(TestCase):
    def setUp(self):
        self.player = GuildUser.objects.create_user(email='player@guild.org', password='Password123!')
        self.dm = GuildUser.objects.create_user(email='dm@guild.org', password='Password123!')
        self.dm.groups.add(Group.objects.get(name='DungeonMasters'))
        self.fallen_char = PlayerCharacter.objects.create(
            name='Ignis',
            player_name='Di',
            character_class='BARD',
            level=6,
            alive=False,
            owner=self.player,
        )

    def test_quest_form_blocks_fallen_characters_on_active_quests(self):
        form = QuestForm(
            data={
                'title': 'Dismantle the Fists of Ord',
                'location': 'Bastions Beaker',
                'awarding_XP': 2000,
                'status': 'DISCOVERED',
                'summary': 'Infiltrate the Bastions Beaker secret hideout and sabotage the cult.',
                'involved_characters': [self.fallen_char.pk],
            }
        )
        self.assertFalse(form.is_valid())

    def test_regular_player_forbidden_from_creating_quests(self):
        self.client.force_login(self.player)
        response = self.client.get(reverse('quest:create'))
        self.assertEqual(response.status_code, 403)

    def test_quest_form_blocks_in_progress_without_characters(self):
        form = QuestForm(
            data={
                'title': 'Dismantle the Fists of Ord',
                'location': 'Bastions Beaker',
                'awarding_XP': 2000,
                'status': 'IN_PROGRESS',
                'summary': 'Infiltrate the Bastions Beaker secret hideout and sabotage the cult.',
                'involved_characters': [],
            }
        )
        self.assertFalse(form.is_valid())