from django.db import migrations

def create_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    players_group = Group.objects.create(name='Players')
    dms_group, _ = Group.objects.create(name='DungeonMasters')

    player_codenames = [] # TODO: figure out all PC permissions

    dm_codenames = [] # TODO: figure out all DM permissions

    players_group.permissions.set(Permission.objects.filter(codename__in=player_codenames))
    dms_group.permissions.set(Permission.objects.filter(codename__in=dm_codenames))

def remove_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=['Players','DungeonMasters']).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
    ]
