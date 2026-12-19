from django.contrib.auth.models import User
from django.contrib.auth.forms import *
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django import forms
from pathlib import Path
from .models import Post, Comment, Profile, Community

MAX_AVATAR_SIZE = 10 * 1024 * 1024
MAX_AVATAR_DIMENSION = 4096
MIN_AVATAR_DIMENSION = 64

ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['description', 'icon']

        widgets = {
            'description': forms.Textarea(attrs={
                'placeholder': 'Tell us about yourself...',
                'rows': 4,
            }),
            'icon': forms.ClearableFileInput(attrs={
                'accept': '.jpg,.jpeg,.png,.webp',
            }),
        }

        labels = {
            'description': 'About me',
            'icon': 'Avatar',
        }

    def clean_icon(self):
        icon = self.cleaned_data.get('icon')
        if not isinstance(icon, UploadedFile):
            return icon
        if icon.size > MAX_AVATAR_SIZE:
            raise ValidationError(
                f'Avatar size must not exceed {MAX_AVATAR_SIZE // 1024 // 1024} MB.'
            )
        extension = Path(icon.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                'Only JPG, JPEG, PNG and WEBP are allowed.'
            )
        image = icon.image
        if image.format not in ALLOWED_FORMATS:
            raise ValidationError(
                'Invalid image format.'
            )
        if (image.width > MAX_AVATAR_DIMENSION or image.height > MAX_AVATAR_DIMENSION):
            raise ValidationError(
                f'Avatar resolution must not exceed {MAX_AVATAR_DIMENSION} × {MAX_AVATAR_DIMENSION} pixels.'
            )
        if (image.width < MIN_AVATAR_DIMENSION or image.height < MIN_AVATAR_DIMENSION):
            raise ValidationError(
                f'Avatar resolution must not be smaller than {MIN_AVATAR_DIMENSION} × {MIN_AVATAR_DIMENSION} pixels.'
            )

        return icon

class RegistrationForm(UserCreationForm):
    username = forms.CharField(label='Username', widget=forms.TextInput(attrs={'class': 'form-input'}))
    first_name = forms.CharField(label='Display name', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    class Meta:
        model = User
        fields = ('username','first_name', 'password1', 'password2')

class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Username', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-input'}))


class PostForm(forms.ModelForm):
    title = forms.CharField(label='Title', max_length=200)
    text = forms.CharField(label='Text', widget=forms.Textarea)
    # Привязка к сообществу необязательна: пустой выбор = пост без сообщества
    community = forms.ModelChoiceField(
        label='Community',
        queryset=Community.objects.none(),
        required=False,
        empty_label='No community',
    )

    class Meta:
        model = Post
        fields = ('title', 'text', 'community')

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Публиковать можно только в те сообщества, где пользователь состоит
        if user is not None and user.is_authenticated:
            self.fields['community'].queryset = user.communities.all()


class CommunityForm(forms.ModelForm):
    name = forms.CharField(label='Name', max_length=50)
    description = forms.CharField(
        label='Description',
        max_length=300,
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
    )

    class Meta:
        model = Community
        fields = ('name', 'description')

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        # unique=True у модели чувствителен к регистру, поэтому проверяем без учёта регистра
        if Community.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError('A community with this name already exists')
        return name


class CommentForm(forms.ModelForm):
    text = forms.CharField(label='Comment', widget=forms.Textarea)

    class Meta:
        model = Comment
        fields = ('text',)



