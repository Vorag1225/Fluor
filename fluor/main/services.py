from django.db import transaction
from django.urls import reverse
from django.db.models import Sum
import base64
import binascii
from datetime import datetime
from django.conf import settings
from django.db.models import Q
from .models import *

@transaction.atomic
def post_vote(user,post_id,sel_value):
    if sel_value not in (-1, 1):
        raise ValueError("Недопустимое значение для оценки")

    post = Post._base_manager.select_for_update().get(pk=post_id)

    vote = VotePost.objects.filter(
        post=post,
        user=user
    ).first()

    current_value = sel_value
    if vote is None:
        VotePost.objects.create(
            post=post,
            user=user,
            value=sel_value
        )
    elif vote.value == sel_value:
        vote.delete()
        current_value = 0
    else:
        vote.value = sel_value
        vote.save(update_fields=["value"])

    score = Post._base_manager.values_list("score", flat=True).get(pk=post_id)

    return {
        "score": score,
        "value": current_value,
    }

@transaction.atomic
def comment_vote(user,comment_id,sel_value):
    if sel_value not in (-1, 1):
        raise ValueError("Недопустимое значение для оценки")

    comment = Comment._base_manager.select_for_update().get(pk=comment_id)

    vote = VoteComment.objects.filter(
        comment=comment,
        user=user
    ).first()

    current_value = sel_value
    if vote is None:
        VoteComment.objects.create(
            comment=comment,
            user=user,
            value=sel_value
        )
    elif vote.value == sel_value:
        vote.delete()
        current_value = 0
    else:
        vote.value = sel_value
        vote.save(update_fields=["value"])

    score = Comment._base_manager.values_list("score", flat=True).get(pk=comment_id)

    return {
        "score": score,
        "value": current_value,
    }


class InvalidCursor(ValueError):
    """Курсор повреждён или подделан."""


def encode_cursor(post):
    # Курсор = id последнего отданного поста
    return str(post.pk)


def decode_cursor(cursor):
    try:
        pk = int(cursor)
    except (TypeError, ValueError):
        raise InvalidCursor("Некорректный курсор")
    if pk < 1:
        raise InvalidCursor("Некорректный курсор")
    return pk


def get_page_size(raw_limit=None):
    """Размер порции: из ?limit= (если передан), иначе FEED_PAGE_SIZE; не больше FEED_MAX_PAGE_SIZE."""
    default = getattr(settings, 'FEED_PAGE_SIZE', 20)
    if raw_limit in (None, ''):
        return default
    try:
        limit = int(raw_limit)
    except (TypeError, ValueError):
        raise ValueError("limit должен быть целым числом")
    if limit < 1:
        raise ValueError("limit должен быть больше 0")
    return limit


def get_feed_page(user, cursor=None, limit=None, queryset=None):
    """Возвращает одну порцию ленты: {'posts': [Post, ...], 'next_cursor': str | None, 'has_more': bool}"""
    limit = limit or get_page_size()
    if queryset is None:
        queryset = Post.objects.get_user_vote(user)

    queryset = queryset.select_related('author').order_by('-id')

    if cursor:
        queryset = queryset.filter(id__lt=decode_cursor(cursor))

    posts = list(queryset[:limit + 1])
    has_more = len(posts) > limit
    posts = posts[:limit]

    return {
        'posts': posts,
        'has_more': has_more,
        'next_cursor': encode_cursor(posts[-1]) if has_more else None,
    }


def serialize_post(post):
    """Пост в виде словаря для JSON (поля те же, что использует feed.html)."""
    return {
        'id': post.pk,
        'title': post.title,
        'text': post.text,
        'url': post.get_absolute_url(),
        'author': {
            'id': post.author_id,
            'first_name': post.author.first_name,
            'url': reverse('profile', kwargs={'id': post.author_id}),
        },
        'created_at': post.created_at.isoformat(),
        'score': post.score,
        'user_vote': post.user_vote,
        'comments_count': post.comments_count,
    }
