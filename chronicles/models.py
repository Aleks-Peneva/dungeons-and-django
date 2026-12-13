from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from character.models import PlayerCharacter
from quest.models import Quest


class GameSession(models.Model):
    title = models.CharField(max_length=200)
    session_date = models.DateField()
    summary = models.TextField()
    gold_awarded = models.PositiveIntegerField(default=0)
    xp_awarded = models.PositiveIntegerField(
        default=100, # decide if you want to keep incremental xp or stick to quest completion xp award only
        validators=[MinValueValidator(0)]
    )

    dungeon_master = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='hosted_sessions',
    )

    featured_quest = models.ForeignKey(
        Quest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sessions',
    )

    attendees = models.ManyToManyField(
        PlayerCharacter,
        related_name='attended_sessions',
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-session_date', '-created_at']

    def clean(self):
        super().clean()
        if self.featured_quest and self.featured_quest.status == 'FAILED':
            raise ValidationError({
                'featured_quest': 'Cannot log a session against a failed quest, create a new quest.'
            })

    def __str__(self):
        return f"{self.title} ({self.session_date})"
