from .models import GuildUser, PlayerProfile
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group

@receiver(post_save, sender=GuildUser)
def create_player_profile(sender, instance, created, **kwargs):
    if created:
        PlayerProfile.objects.create(
            user=instance,
            display_name=instance.email.split('@')[0],
        )
        players_group, _ = GuildUser.objects.get_or_create('Players')
        instance.groups.add(players_group)
