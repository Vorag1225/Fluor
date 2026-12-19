from django.db import models
from django.db.models.functions import Coalesce
from django.contrib.auth.models import User
from django.urls import reverse
# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE) # привязка к пользователю
    description = models.CharField(max_length=150, blank=True)  # описание профиля
    icon = models.ImageField(                                   # заготовка для иконок пользователей
        upload_to='profile_icons/',
        blank=True,
        null=True
    )

    def get_absolute_url(self): # в админке позволяет перейти на страницу профиля
        return reverse('profile', kwargs={'id': self.user.id})

class PostManager(models.Manager):
    def get_user_vote(self,user):
        if not user.is_authenticated:
            return self.get_queryset().annotate(
                user_vote=models.Value(0),
            )
        else:
            request_vote = VotePost.objects.filter(
                post_id=models.OuterRef('pk'),
                user=user,
            ).values('value')[:1]

            return self.get_queryset().annotate(
                user_vote=Coalesce(
                    models.Subquery(request_vote),
                    models.Value(0)
                )
            )

class Community(models.Model):
    name = models.CharField(max_length=50, unique=True)             # Название сообщества
    description = models.CharField(max_length=300, blank=True)      # Краткое описание
    creator = models.ForeignKey(                                    # Кто создал сообщество
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_communities'
    )
    members = models.ManyToManyField(                               # Участники (через таблицу CommunityMember)
        User,
        through='CommunityMember',
        related_name='communities'
    )
    created_at = models.DateTimeField(auto_now_add=True)            # Когда создано

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('community', kwargs={'id': self.id})


class CommunityMember(models.Model):
    community = models.ForeignKey(                                  # В каком сообществе состоит
        Community,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    user = models.ForeignKey(                                       # Какой пользователь
        User,
        on_delete=models.CASCADE,
        related_name='community_memberships'
    )
    joined_at = models.DateTimeField(auto_now_add=True)             # Когда вступил

    class Meta:
        constraints = [
            models.UniqueConstraint(                                # Один пользователь — одно членство
                fields=['community', 'user'],                       # в одном сообществе
                name='unique_community_member'
            )
        ]

    def __str__(self):
        return f'{self.user} in {self.community}'


class Post(models.Model):
    author = models.ForeignKey(                             # Автор поста
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )
    title = models.CharField(max_length=200)                # Заголовок поста
    text = models.TextField()                               # Текст поста
    community = models.ForeignKey(                          # Сообщество, к которому привязан пост (необязательно)
        Community,
        on_delete=models.SET_NULL,                          # Удалили сообщество — пост остаётся, но без привязки
        null=True,
        blank=True,
        related_name='posts'
    )
    created_at = models.DateTimeField(auto_now_add=True)    # Когда был создан пост
    score = models.IntegerField(default=0)                  # Рейтинг
    comments_count = models.IntegerField(default=0)         # Кол-во комментариев
    objects = PostManager()

    class Meta:
        indexes = [
            # Под курсорную пагинацию ленты: ORDER BY created_at DESC, id DESC
            models.Index(fields=['-created_at', '-id'], name='post_feed_idx'),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('post', kwargs={'id': self.id})

class VotePost(models.Model):
    class Value(models.IntegerChoices):                       # Варианты голосов
        UPVOTE = 1, "UP"
        DOWNVOTE = -1, "DOWN"


    post = models.ForeignKey( Post, on_delete=models.CASCADE) # К какому посту привязан
    user = models.ForeignKey( User, on_delete=models.CASCADE) # К какому пользователю привязан
    value = models.SmallIntegerField(choices=Value.choices)   # Какой голос выбрал(вверх или вниз)
    created_at = models.DateTimeField(auto_now_add=True)      # Когда голос создан

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],                      # Органичивает создание нескольких голосов от
                name='unique_post_vote'                            # одного пользователя к одному посту
            ),
            models.CheckConstraint(                           # Запрещает хранить недопустимые значения в поле
                condition=models.Q(value__in=[1, -1]),        # на уровне БД
                name="post_vote_value_must_be_valid",
            )
        ]

class CommentManager(models.Manager):
    def get_user_vote(self,user):
        if not user.is_authenticated:
            return self.get_queryset().annotate(
                user_vote=models.Value(0),
            )
        else:
            request_vote = VoteComment.objects.filter(
                comment_id=models.OuterRef('pk'),
                user=user,
            ).values('value')[:1]

            return self.get_queryset().annotate(
                user_vote=Coalesce(
                    models.Subquery(request_vote),
                    models.Value(0)
                )
            )

class Comment(models.Model):
    post = models.ForeignKey(                               # К какому посту относится комментарий
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(                             # Автор комментария
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    score = models.IntegerField(default=0)
    text = models.TextField()                               # Текст комментария
    created_at = models.DateTimeField(auto_now_add=True)    # Когда был создан комментарий

    objects = CommentManager()

    class Meta:
        ordering = ['created_at']                           # Старые сверху, новые снизу

    def __str__(self):
        return f'{self.author} → {self.post}: {self.text[:30]}'

    def get_absolute_url(self):
        return reverse('post',kwargs={'id': self.post_id},query={'comment':self.id})

class VoteComment(models.Model):
    class Value(models.IntegerChoices):                       # Варианты голосов
        UPVOTE = 1, "UP"
        DOWNVOTE = -1, "DOWN"

    comment = models.ForeignKey( Comment, on_delete=models.CASCADE) # К какому посту привязан
    user = models.ForeignKey( User, on_delete=models.CASCADE) # К какому пользователю привязан
    value = models.SmallIntegerField(choices=Value.choices)   # Какой голос выбрал(вверх или вниз)
    created_at = models.DateTimeField(auto_now_add=True)      # Когда голос создан

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'comment'],                      # Органичивает создание нескольких голосов от
                name='unique_comment_vote'                       # одного пользователя к одному посту
            ),
            models.CheckConstraint(                              # Запрещает хранить недопустимые значения в поле
                condition=models.Q(value__in=[1, -1]),           # на уровне БД
                name="comment_vote_value_must_be_valid",
            )
        ]


