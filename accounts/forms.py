from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class RegisterForm(UserCreationForm):
    """Extends Django's built-in UserCreationForm with an email field."""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    """Used on the 'Edit Profile' page for bio + avatar upload."""
    class Meta:
        model = Profile
        fields = ['bio', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell people about yourself...'}),
        }


class UserUpdateForm(forms.ModelForm):
    """Lets a user update their first/last name alongside their Profile."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name']
