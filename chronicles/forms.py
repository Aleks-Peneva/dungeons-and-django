from django import forms
from character.models import PlayerCharacter
from chronicles.models import GameSession
from datetime import date


class BaseGameSessionForm(forms.ModelForm):
    class Meta:
        model = GameSession
        fields = ('title', 'session_date', 'featured_quest', 'attendees', 'xp_awarded', 'gold_awarded', 'summary')
        labels = {
            'title': 'Session Title',
            'session_date': 'Date Played On',
            'featured_quest': 'Featured Quest',
            'attendees': 'Participating Characters',
            'gold_awarded': 'Total Gold Awarded to Characters',
            'xp_awarded': 'XP Awarded (per Character)',
            'summary': 'Session Notes',
        }
        help_texts = {
            'featured_quest': 'You can connect the session to a specific quest.',
            'attendees': 'Living characters who are involved in this specific adventure.',
            'xp_awarded': '0 XP or more.'
        }
        error_messages = {
            'title': {
                'required': 'The session needs a title lest it be forgotten.',
                'max_length': 'Session title must be between 1 and 200 characters.',
            },
            'session_date': {
                'required': 'Specify on which date the session was played.',
                'invalid': 'Enter a valid date in YYYY-MM-DD format.',
            },
            'summary': {
                'required': 'The session needs at least a quick summary lest it be forgotten.',
            }
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Session 1: The Festival of Merit',
            }),
            'session_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'featured_quest': forms.Select(attrs={'class': 'form-select'}),
            'attendees': forms.CheckboxSelectMultiple(),
            'xp_awarded': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'gold_awarded': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'summary': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Describe key events, introduced NPCs, defeated enemies, discovered places...',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['attendees'].queryset = PlayerCharacter.objects.filter(alive=True)

    def clean_session_date(self):
        session_date = self.cleaned_data.get('session_date')
        if session_date and session_date > date.today():
            raise forms.ValidationError('Session date cannot be in the future.')
        return session_date

    def clean(self):
        cleaned_data = super().clean()
        attendees = cleaned_data.get('attendees')
        xp_awarded = cleaned_data.get('xp_awarded')

        if xp_awarded and xp_awarded > 0 and not attendees:
            self.add_error('attendees', 'Choose at least one character to award XP to.')

        return cleaned_data

class GameSessionCreateForm(BaseGameSessionForm):
    class Meta(BaseGameSessionForm.Meta):
        pass

class GameSessionUpdateForm(BaseGameSessionForm):
    class Meta(BaseGameSessionForm.Meta):
        pass

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['session_date'].disabled = True
        self.fields['session_date'].help_text = 'Session date cannot be changed once set.'
