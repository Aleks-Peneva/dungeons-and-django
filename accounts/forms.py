from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import PlayerProfile

GuildUser = get_user_model()

class GuildUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        label='Player Email',
        help_text='Used to log into The Guild Ledger.',
        error_messages={
            'required': 'Please enter an email address to register.',
            'invalid': 'Enter a valid email address (e.g. tasha@cauldron.com).',
            'unique': 'A player with this email is already registered.',
        },
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'tasha@cauldron.com',
        }),
    )

    class Meta:
        model = GuildUser
        fields = ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = 'Password'
        self.fields['password1'].help_text = 'Minimum 8 characters; avoid common words.'
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a strong password',
        })
        self.fields['password2'].label = 'Confirm Password'
        self.fields['password2'].help_text = 'Enter the same password again for verification.'
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Repeat your password',
        })


class GuildUserLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'tasha@cauldron.com',
            'autofocus': True,
        }),
        error_messages={
            'required': 'Enter your registered email address.',
        },
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
        }),
        error_messages={
            'required': 'Enter your password to enter the Guildhall.',
        },
    )


class ProfileUpdateForm(forms.ModelForm):
    email = forms.EmailField(
        label='Account Email',
        disabled=True,
        required=False,
        help_text='Account email cannot be changed from the profile editor.',
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = PlayerProfile
        fields = ('email', 'display_name', 'discord_tag', 'bio', 'avatar')
        labels = {
            'display_name': 'Guild Alias',
            'discord_tag': 'Discord Handle',
            'bio': 'Player Bio & Availability',
            'avatar': 'Profile Avatar',
        }
        help_texts = {
            'discord_tag': 'Optional handle so Dungeon Masters can coordinate sessions.',
            'avatar': 'Upload a PNG, JPG, or WebP portrait (max 2 MB).',
        }
        widgets = {
            'display_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. DM_Aleks or Nika the Devoured',
            }),
            'discord_tag': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. aleks#1234',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Preferred days to play, time zone, or character notes...',
            }),
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['email'].initial = self.instance.user.email

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar and hasattr(avatar, 'size') and avatar.size > 2 * 1024 * 1024: # size > 2 MB
            raise forms.ValidationError('Avatar image size must not exceed 2 MB.')
        return avatar
