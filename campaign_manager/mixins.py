from django.contrib.auth.mixins import UserPassesTestMixin

def is_dungeon_master(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name='DungeonMasters').exists())

class DungeonMasterRequiredMixin(UserPassesTestMixin):
    permission_denied_message = 'Only Dungeon Masters can perform this action.'

    def test_func(self):
        return is_dungeon_master(self.request.user)

class OwnerOrDungeonMasterRequiredMixin(UserPassesTestMixin):
    permission_denied_message = 'You can only modify records that belong to you.'

    def test_func(self):
        user = self.request.user
        if is_dungeon_master(user):
            return True

        obj = self.get_object()
        if hasattr(obj, 'owner'):
            return obj.owner == user
        if hasattr(obj, 'created_by'):
            return obj.created_by == user
        if hasattr(obj, 'dungeon_master'):
            return obj.dungeon_master == user
        if hasattr(obj, 'character') and hasattr(obj.character, 'owner'):
            return obj.character.owner == user
        return False
