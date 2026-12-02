from django.contrib.auth.models import User
from django.contrib.auth.forms import *
from django import forms
from .models import Post, Comment, Community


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
    # Привязка к сообществу необязательна: пустой выбор = пост без сообщества
    community = forms.ModelChoiceField(
        label='Сообщество',
        queryset=Community.objects.none(),
        required=False,
        empty_label='Без сообщества',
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
    name = forms.CharField(label='Название', max_length=50)
    description = forms.CharField(
        label='Описание',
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
            raise forms.ValidationError('Сообщество с таким названием уже существует')
        return name


class CommentForm(forms.ModelForm):
    text = forms.CharField(label='Комментарий', widget=forms.Textarea)

    class Meta:
        model = Comment
        fields = ('text',)
