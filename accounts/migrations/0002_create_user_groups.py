from django.db import migrations

def create_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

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

    players_group.permissions.set(Permission.objects.filter(codename__in=player_codenames))
    dms_group.permissions.set(Permission.objects.filter(codename__in=dm_codenames))

def remove_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=['Players','DungeonMasters']).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
        ('character', '0001_initial'),
        ('quest', '0001_initial'),
        ('chronicles', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_groups, remove_groups),
    ]
