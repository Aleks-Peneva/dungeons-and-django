from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from .managers import GuildUserManager

class GuildUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(max_length=255, unique=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = GuildUserManager()

    def __str__(self):
        return self.email



class PlayerProfile(models.Model):
    user = models.OneToOneField(
        GuildUser,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='profile')

    display_name = models.CharField(max_length=100, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    # TODO: maybe add field for other related profiles like discord/roll20/foundry etc.
    discord_tag = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.display_name or self.user.email