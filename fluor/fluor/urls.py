"""
URL configuration for fluor project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from main.views import *

urlpatterns = [
    path('', main_view, name='main'),
    path('admin/', admin.site.urls, name='admin'),
    path('registration/', RegistrationUser.as_view(), name='registration'),
    path('login/', LoginUser.as_view(), name='login'),
    path('logout/',logout_user,name='logout'),
    path('users/<int:id>',profile_view, name = 'profile'),
    path('edit/profile',edit_profile,name = 'edit_profile'),
    path('posts/create/', create_post_view, name='create_post'),    # Создание поста
    path('posts/<int:id>/', post_view, name='post'),    # Маршрут для поста
    path('communities/', communities_view, name='communities'),    # Список сообществ
    path('communities/create/', create_community_view, name='create_community'),
    path('communities/<int:id>/', community_view, name='community'),
    path('communities/<int:id>/join/', join_community_view, name='join_community'),
    path('communities/<int:id>/leave/', leave_community_view, name='leave_community'),
    path('api/communities/<int:id>/posts/', community_posts_api, name='community_posts_api'),
    path('api/feed/', feed_api, name='feed_api'),   # Подгрузка следующих постов ленты
    path('api/users/<int:id>/posts/', user_posts_api, name='user_posts_api'),
    path('api/posts/<int:post_id>/vote/', post_vote_api, name='vote_api'),
    path('api/comments/<int:comment_id>/vote/', comment_vote_api, name='comment_vote_api'),
]

handler404 = error_404_view

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )