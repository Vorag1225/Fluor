from django.db import transaction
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