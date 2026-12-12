from django.contrib import admin
from .models import GameSession

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'session_date', 'dungeon_master', 'featured_quest', 'xp_awarded')
    list_filter = ('session_date',)
    search_fields = ('title', 'session_date')
    filter_horizontal = ('attendees',)
    