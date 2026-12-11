from .models import GuildUser, PlayerProfile
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=GuildUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        PlayerProfile.objects.create(
            user=instance,
            display_name=instance.email.split('@')[0],
        )