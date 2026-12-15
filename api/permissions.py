from rest_framework import permissions
from campaign_manager.mixins import is_dungeon_master

class IsOwnerOrDungeonMasterOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user
        if not user or not user.is_authenticated:
            return False

        if is_dungeon_master(user):
            return True

        if hasattr(user, 'owner'):
            return obj.owner == user
        if hasattr(user, 'created_by'):
            return obj.created_by == user
        return False

class IsDungeonMasterOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return is_dungeon_master(request.user)