from django.contrib.auth.models import User
from django.contrib.auth.forms import *
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django import forms
from pathlib import Path
from .models import Post, Comment,Profile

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
                'placeholder': 'Расскажите о себе...',
                'rows': 4,
            }),
            'icon': forms.ClearableFileInput(attrs={
                'accept': '.jpg,.jpeg,.png,.webp',
            }),
        }

        labels = {
            'description': 'О себе',
            'icon': 'Аватар',
        }

    def clean_icon(self):
        icon = self.cleaned_data.get('icon')
        if not isinstance(icon, UploadedFile):
            return icon
        if icon.size > MAX_AVATAR_SIZE:
            raise ValidationError(
                f'Размер аватара не должен превышать {MAX_AVATAR_SIZE // 1024 // 1024} МБ.'
            )
        extension = Path(icon.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                'Разрешены только JPG, JPEG, PNG и WEBP.'
            )
        image = icon.image
        if image.format not in ALLOWED_FORMATS:
            raise ValidationError(
                'Недопустимый формат изображения.'
            )
        if (image.width > MAX_AVATAR_DIMENSION or image.height > MAX_AVATAR_DIMENSION):
            raise ValidationError(
                f'Разрешение аватара не должно превышать {MAX_AVATAR_DIMENSION} × {MAX_AVATAR_DIMENSION} пикселей.'
            )
        if (image.width < MIN_AVATAR_DIMENSION or image.height < MIN_AVATAR_DIMENSION):
            raise ValidationError(
                f'Разрешение аватара не должно быть меньше {MIN_AVATAR_DIMENSION} × {MIN_AVATAR_DIMENSION} пикселей.'
            )

        return icon

class RegistrationForm(UserCreationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={'class': 'form-input'}))
    first_name = forms.CharField(label='Отображаемое имя', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    password2 = forms.CharField(label='Повтор пароля', widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    class Meta:
        model = User
        fields = ('username','first_name', 'password1', 'password2')

class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-input'}))


class PostForm(forms.ModelForm):
    title = forms.CharField(label='Заголовок', max_length=200)
    text = forms.CharField(label='Текст', widget=forms.Textarea)

    class Meta:
        model = Post
        fields = ('title', 'text')


class CommentForm(forms.ModelForm):
    text = forms.CharField(label='Комментарий', widget=forms.Textarea)

    class Meta:
        model = Comment
        fields = ('text',)

