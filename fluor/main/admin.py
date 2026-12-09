from django.contrib import admin
from .models import *
# Register your models here.
@admin.register(Profile)
class PostAdmin(admin.ModelAdmin):
    list_display = ['user','description','icon']
    list_filter = []
    search_fields = ['user__username','user__first_name']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author','score', 'created_at','comments_count']
    list_filter = ['created_at']
    search_fields = ['title', 'text', 'author__username', 'author__first_name']
    readonly_fields = ['score', 'created_at','comments_count']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['post', 'author', 'created_at','score']
    list_filter = ['created_at']
    search_fields = ['text', 'author__username', 'post__title']


@admin.register(VotePost)
class VotePostAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'value', 'created_at']
    list_filter = ['user', 'post', 'value', 'created_at']

@admin.register(VoteComment)
class VoteCommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'comment_id', 'value', 'created_at']
    list_filter = ['user', 'comment_id', 'value', 'created_at']