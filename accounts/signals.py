from .models import GuildUser, PlayerProfile
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import Group

@receiver(post_save, sender=GuildUser)
def create_player_profile(sender, instance, created, **kwargs):
    if created:
        PlayerProfile.objects.get_or_create(
            user=instance,
            defaults={'display_name': instance.email.split('@')[0]},
        )
        players_group = Group.objects.filter(name='Players').first()
        if players_group:
            instance.groups.add(players_group)
