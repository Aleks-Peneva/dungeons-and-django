from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from campaign_manager.templatetags.guild_extras import level_tier
from character.forms import PlayerCharacterUpdateForm, InventoryItemForm
from character.models import PlayerCharacter, InventoryItem

GuildUser = get_user_model()

class CharacterAndInventoryTests(TestCase):
    def setUp(self):
        self.owner = GuildUser.objects.create_user(email='player1@guild.org', password='Password123!')
        self.other_user = GuildUser.objects.create_user(email='player2@guild.org', password='Password123!')
        self.dm_user = GuildUser.objects.create_user(email='dm@guild.org', password='Password123!')
        dm_group, _ = Group.objects.get_or_create(name='DungeonMasters')
        self.dm_user.groups.add(dm_group)
        self.character = PlayerCharacter.objects.create(
            name='Nika',
            player_name='Aleks',
            character_class='PALADIN',
            level=7,
            alive=True,
            owner=self.owner,
        )

    def test_character_update_form_disables_name_field(self):
        form = PlayerCharacterUpdateForm(instance=self.character)
        self.assertTrue(form.fields['name'].disabled)

    def test_inventory_form_blocks_attuning_unattunable_item(self):
        form = InventoryItemForm(
            data={
                # 'character': self.character,
                'character': self.character.pk,
                'name': '50ft. hemp rope',
                'quantity': 1,
                'requires_attunement': False,
                'is_attuned': True,
            },
            user=self.owner,
        )
        self.assertFalse(form.is_valid())
        self.assertIn('is_attuned', form.errors)

    def test_inventory_form_enforces_three_attuned_items_cap(self):
        InventoryItem.objects.create(
            character=self.character,
            name='Ring of Protection',
            quantity=3,
            requires_attunement=True,
            is_attuned=True,
        )
        form = InventoryItemForm(
            data={
                'character': self.character.pk,
                'name': 'Boots of Elvenkind',
                'quantity': 1,
                'requires_attunement': True,
                'is_attuned': True,
            },
            user=self.owner,
        )
        self.assertFalse(form.is_valid())

    def test_anonymous_user_redirected_from_character_create(self):
        response = self.client.get(reverse('character:create'))
        self.assertEqual(response.status_code, 302)

    def test_non_owner_gets_403_on_character_update_but_dm_gets_200(self):
        url = reverse('character:update', kwargs={'pk': self.character.pk})
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.dm_user)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_level_tier_filter(self):
        self.assertIn('Local Heroes',level_tier(1))
        self.assertIn('Heroes of the Realm',level_tier(5))
        self.assertIn('Masters of the Realm',level_tier(11))
        self.assertIn('Masters of the World',level_tier(20))

    def test_inventory_form_filters_character_queryset_for_regular_player(self):
        other_char = PlayerCharacter.objects.create(
            name='Yuzu',
            player_name='Ash',
            character_class='WIZARD',
            level=7,
            alive=True,
            owner=self.other_user,
        )
        form = InventoryItemForm(user=self.owner)
        qs = form.fields['character'].queryset
        # self.assertIn(self.character.pk, qs)
        self.assertIn(self.character, qs)
        self.assertNotIn(other_char, qs)