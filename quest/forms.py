from django import forms
from django.core.exceptions import ValidationError
from .models import Quest

class QuestForm(forms.ModelForm):
    class Meta:
        model = Quest
        exclude = ('created_by',)
        labels = {
            'title': 'Quest Title',
            'location': 'Quest Location',
            'awarding_XP': 'XP awarded to players',
            'status': 'Quest Status',
            'summary': 'Quest Summary',
            'involved_characters': 'Characters on quest'
        }
        help_texts = {
            'awarding_XP': 'XP awarded to players if they complete the quest successfully (min 1,000 XP).',
            'involved_characters': 'Only living characters can embark/remain on active quests.'
        }
        error_messages = {
            'title': {
                'required': 'Please enter a title for this quest.',
                'max_length': 'Quest title cannot exceed 200 characters.',
            },
            'location': {
                'required': 'Specify where in the world this quest takes place.',
                'max_length': 'Location title cannot exceed 200 characters.',
            },
            'awarding_XP': {
                'required': 'Specify the XP reward for this quest.',
                'min_value': 'Quest XP reward must be at least 1,000.',
            },
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Wild Sheep Chase'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Tumbleton Forest'}),
            'awarding_XP': forms.NumberInput(attrs={'class': 'form-control', 'min': 1000}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                             'placeholder': 'A transmutated sheep leads the party on a wild chase...'}),
            'involved_characters': forms.CheckboxSelectMultiple(),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        characters = cleaned_data.get('involved_characters')

        if status == 'IN_PROGRESS' and (not characters or characters.count() == 0):
            raise ValidationError('You cannot complete this quest without any characters')

        if characters:
            fallen = [c.name for c in characters if not c.alive]
            if fallen and status in ['DISCOVERED', 'IN_PROGRESS']:
                raise ValidationError(f'Dead characters must be removed from the quest: {', '.join(fallen)}')
            return cleaned_data

class QuestFilterForm(forms.Form):
    status = forms.ChoiceField(
        required=False,
        label='Status',
        choices=[('', 'All Statuses')] + list(Quest._meta.get_field('status').choices),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    sort = forms.ChoiceField(
        required=False,
        label='Sort By',
        choices=[
            ('', 'Newest First'),
            ('awarding_XP', 'XP Reward (Low to High)'),
            ('-awarding_XP', 'XP Reward (High to Low)'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )