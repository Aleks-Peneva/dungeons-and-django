from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from character.models import PlayerCharacter
from chronicles.models import GameSession
from chronicles.forms import GameSessionCreateForm, GameSessionUpdateForm

GuildUser = get_user_model()

class ChroniclesTests(TestCase):
    def setUp(self):
        self.player = GuildUser.objects.create_user(email='player@guild.org', password='Password123!')
        self.dm = GuildUser.objects.create_user(email='dm@guild.org', password='Password123!')
        self.dm.groups.add(Group.objects.get(name='DungeonMasters'))

        self.alive_character = PlayerCharacter.objects.create(
            name='Aster',
            player_name='Criss',
            character_class='FIGHTER',
            level=6,
            alive=True,
            owner=self.player,
        )
        self.fallen_character = PlayerCharacter.objects.create(
            name='Clancy',
            player_name='Criss',
            character_class='DRUID',
            level=6,
            alive=False,
            owner=self.player,
        )

    def test_session_form_excludes_fallen_characters_from_attendees(self):
        form = GameSessionCreateForm()
        qs = form.fields['attendees'].queryset
        self.assertIn(self.alive_character, qs)
        self.assertNotIn(self.fallen_character, qs)

    def test_session_form_rejects_future_date(self):
        tomorrow = date.today() + timedelta(days=1)
        form = GameSessionCreateForm(
            data={
                'title': 'Zig Goes the Zag',
                'session_date': tomorrow,
                'attendees': [self.alive_character.pk],
                'xp_awarded': 100,
                'gold_awarded': 100,
                'summary': 'Tik Goes the Tok.',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('session_date', form.errors)

    def test_regular_player_forbidden_from_creatin_session(self):
        self.client.force_login(self.player)
        response = self.client.get(reverse('session-create'))
        self.assertEqual(response.status_code, 403)

    def test_session_update_form_disables_session_data(self):
        session = GameSession.objects.create(
            title='On the road to Bazzoxan',
            session_date=date.today(),
            dungeon_master=self.dm,
            xp_awarded=100,
            gold_awarded=100,
            summary='The party travels to Bazzoxan through the demonic wastes.',
        )
        form = GameSessionUpdateForm(instance=session)
        self.assertTrue(form.fields['session_date'].disabled)
