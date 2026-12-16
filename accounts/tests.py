import asyncio
from django.core import mail
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse
from campaign_manager.tasks import send_welcome_email_async
from accounts.forms import ProfileUpdateForm, GuildUserCreationForm

GuildUser = get_user_model()

class AccountsAndAuthTest(TestCase):
    # def setUp(self):
    #     pass

    def test_user_creation_auto_creates_profile_and_adds_player_group(self):
        user = GuildUser.objects.create_user(email='igni@grinners.org', password='Password123!')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertEqual(user.profile.display_name, 'igni')
        self.assertTrue(user.groups.filter(name='Players').exists())

    def test_admin_groups_exist_with_distinct_permissions(self):
        players = Group.objects.get(name='Players')
        dms = Group.objects.get(name='DungeonMasters')
        self.assertGreater(dms.permissions.count(), players.permissions.count())
        self.assertTrue(dms.permissions.filter(codename='add_quest').exists())
        self.assertFalse(players.permissions.filter(codename='add_quest').exists())

    def test_profile_view_redirects_anonymous_and_loads_for_authenticated_user(self):
        response = self.client.get(reverse('profile-detail'))
        self.assertEqual(response.status_code, 302)

        user = GuildUser.objects.create_user(email='igni@grinners.org', password='Password123!')
        self.client.force_login(user)
        auth_response = self.client.get(reverse('profile-detail'))
        self.assertEqual(auth_response.status_code, 200)

    def test_profile_update_form_disables_email_field(self):
        user = GuildUser.objects.create_user(email='igni@grinners.org', password='Password123!')
        # form = ProfileUpdateForm(instance=user)
        form = ProfileUpdateForm(instance=user.profile)
        self.assertTrue(form.fields['email'].disabled)


    def test_registration_form_rejects_case_insensitive_duplicate_email(self):
        GuildUser.objects.create_user(email='igni@grinners.org', password='Password123!')
        form = GuildUserCreationForm(
            data={
                'email': 'IGNI@grinners.org',
                'password1': 'OtherPassword123!',
                'password2': 'OtherPassword123!',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_async_welcome_email_dispatches_message(self):
        asyncio.run(send_welcome_email_async('igni@grinners.org', 'Igni'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Igni', mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].to, ['igni@grinners.org'])


