import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='PlayerCharacter',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200, unique=True)),
                ('character_class', models.CharField(choices=[('ARTIFICER', 'Artificer'), ('BARBARIAN', 'Barbarian'), ('BARD', 'Bard'), ('CLERIC', 'Cleric'), ('DRUID', 'Druid'), ('FIGHTER', 'Fighter'), ('MONK', 'Monk'), ('PALADIN', 'Paladin'), ('RANGER', 'Ranger'), ('ROGUE', 'Rogue'), ('SORCERER', 'Sorcerer'), ('WARLOCK', 'Warlock'), ('WIZARD', 'Wizard')], default='ARTIFICER', max_length=30)),
                ('character_race', models.CharField(choices=[('HUMAN', 'Human'), ('DWARF', 'Dwarf'), ('ELF', 'Elf'), ('HALFLING', 'Halfling'), ('DRAGONBORN', 'Dragonborn'), ('GNOME', 'Gnome'), ('HALF_ELF', 'Half-Elf'), ('HALF_ORC', 'Half-Orc'), ('ORC', 'Orc'), ('TIEFLING', 'Tiefling')], default='HUMAN', max_length=30)),
                ('level', models.IntegerField(default=1, validators=[django.core.validators.MinValueValidator(1, message='Character level cannot drop below level 1.'), django.core.validators.MaxValueValidator(20, message='Maximum level reached.')])),
                ('notes', models.TextField(blank=True)),
                ('player_name', models.CharField(max_length=200)),
                ('alive', models.BooleanField(default=True)),
            ],
            options={
                'ordering': ['-level', 'name'],
            },
        ),
        migrations.CreateModel(
            name='InventoryItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200)),
                ('description', models.TextField(blank=True)),
                ('quantity', models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1, message='Item quantity must be at least 1.')])),
                ('requires_attunement', models.BooleanField(default=False)),
                ('is_attuned', models.BooleanField(default=False)),
                ('character', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inventory', to='character.playercharacter')),
            ],
            options={
                'ordering': ['name'],
            },
        ),
    ]
