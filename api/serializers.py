from rest_framework import serializers

from character.models import InventoryItem, PlayerCharacter
from chronicles.models import GameSession
from quest.models import Quest


class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = ('id', 'name', 'quantity', 'requires_attunement', 'is_attuned', 'description')

class PlayerCharacterSerializer(serializers.ModelSerializer):
    owner_email = serializers.ReadOnlyField(source='owner.email')
    class_display = serializers.ReadOnlyField(source='get_character_class_display')
    inventory = InventoryItemSerializer(many=True, read_only=True)
    attuned_count = serializers.SerializerMethodField()

    class Meta:
        model = PlayerCharacter
        fields = ('id', 'name', 'player_name', 'character_class', 'class_display',
                  'level', 'alive', 'notes', 'owner_email', 'attuned_count', 'inventory')
        read_only_fields = ('owner_email',)

    def get_attuned_count(self, obj):
        return sum(item.quantity for item in obj.inventory.filter(is_attuned=True))

    def validate_level(self, value):
        if not 1 <= value <= 20:
            raise serializers.ValidationError('Character level must be between 1 and 20')
        return value

class QuestSerializer(serializers.ModelSerializer):
    created_by_email = serializers.ReadOnlyField(source='created_by.email')
    status_display = serializers.ReadOnlyField(source='get_status_display')
    involved_characters = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=PlayerCharacter.objects.filter(alive=True),
        required=False,
        style={'base_template': 'checkbox_multiple.html'},
    )
    involved_character_name = serializers.SlugRelatedField(
        source='involved_character',
        many=True,
        read_only=True,
        slug_field='name'
    )

    class Meta:
        model = Quest
        fields = ('id', 'title', 'location', 'awarding_XP','status', 'status_display', 'summary',
                  'created_by_email','involved_characters', 'involved_character_name','created_at')
        read_only_fields = ('created_by_email','created_at')


class GameSessionSerializer(serializers.ModelSerializer):
    dm_email = serializers.ReadOnlyField(source='dungeon_master.email')
    featured_quest_title = serializers.ReadOnlyField(source='featured_quest.title')

    class Meta:
        model = GameSession
        fields = ('id', 'title','session_date','featured_quest','featured_quest_title','attendees',
                  'xp_awarded', 'gold_awarded', 'summary','dm_email')
        read_only_fields = ('dm_email',)

