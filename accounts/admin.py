from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import GuildUser, PlayerProfile

class PlayerProfileInline(admin.StackedInline):
    model = PlayerProfile
    can_delete = False

@admin.register(GuildUser)
class GuildUserAdmin(UserAdmin):
    model = GuildUser
    inlines = (PlayerProfileInline,)
    list_display = ('email', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'groups')
    search_fields = ('email',)
    ordering = ('email',) # override default of username so it doesn't cause errors

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_joined')}),
    )

    readonly_fields = ('last_login', 'date_joined')
    add_fieldsets = (
        (None, {
            'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active')
        }),
    )