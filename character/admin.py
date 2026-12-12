from django.contrib import admin
from .models import PlayerCharacter, InventoryItem

@admin.register(PlayerCharacter)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ('name', 'character_class', 'character_race', 'level', 'owner')
    list_filter = ('alive', 'character_class', 'character_race')
    search_fields = ('name', 'owner__email', 'player_name')

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'character', 'quantity', 'requires_attunement', 'is_attuned')
    list_filter = ('requires_attunement', 'is_attuned')
    search_fields = ('name', 'character__name')