from .models import GuildUser, PlayerProfile
from django.db.models.signals import post_save, post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import Group, Permission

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

@receiver(post_migrate)
def setup_default_groups(sender, **kwargs):
    if sender.name != 'accounts':
        return

    players_group, _ = Group.objects.get_or_create(name='Players')
    dms_group, _ = Group.objects.get_or_create(name='DungeonMasters')

    player_codenames = [
        'add_playercharacter', 'change_playercharacter', 'delete_playercharacter', 'view_playercharacter',
        'add_inventoryitem', 'change_inventoryitem', 'delete_inventoryitem', 'view_inventoryitem',
        'view_quest', 'view_gamesession',
    ]
    dm_codenames = player_codenames + [
        'add_quest', 'change_quest', 'delete_quest',
        'add_gamesession', 'change_gamesession', 'delete_gamesession',
    ]

    player_perms = Permission.objects.filter(codename__in=player_codenames)
    dm_perms = Permission.objects.filter(codename__in=dm_codenames)

    if player_perms.exists():
        players_group.permissions.set(player_perms)
    if dm_perms.exists():
        dms_group.permissions.set(dm_perms)
