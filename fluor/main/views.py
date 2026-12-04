from django.http import HttpResponse,Http404,JsonResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.views.generic.edit import CreateView
from django.views.decorators.http import require_POST, require_GET
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .forms import *
from .models import *
from .services import *
import json


# Create your views here.
def main_view(request):
    # Отдаёт только первую порцию постов, остальные подгружаются через feed_api
    page = get_feed_page(request.user)

    context = {
        'posts': page['posts'],
        'has_more': page['has_more'],
        'next_cursor': page['next_cursor'],
    }

    return render(request, 'html/feed.html', context)

@require_GET
def feed_api(request):
    """GET /api/feed/?cursor=<next_cursor>&limit=<n> — следующая порция постов ленты."""
    try:
        limit = get_page_size(request.GET.get('limit'))
        page = get_feed_page(
            request.user,
            cursor=request.GET.get('cursor') or None,
            limit=limit,
        )
    except (InvalidCursor, ValueError) as e:
        return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({
        "posts": [serialize_post(p) for p in page['posts']],
        "has_more": page['has_more'],
        "next_cursor": page['next_cursor'],
    })

def post_view(request, id):
    post = get_object_or_404(Post.objects.get_user_vote(request.user), id=id)
    comments = Comment.objects.get_user_vote(request.user).filter(post=post).order_by('-created_at')

    if request.method == 'POST':
        # Комментировать могут только авторизованные пользователи
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={request.path}")

        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('post', id=post.id)     # Redirect после POST, чтобы не было повторной отправки при F5
    else:
        comment_form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }

    return render(request, 'html/post.html', context)

@login_required
def create_post_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user              # Автор берётся из сессии, а не из формы
            post.save()
            return redirect('post', id=post.id)
    else:
        form = PostForm()

    return render(request, 'html/create_post.html', {'form': form})

class RegistrationUser(CreateView):
    form_class = RegistrationForm
    template_name = 'html/registration.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Регистрация'
        return context

    def form_valid(self, form):
        user = form.save()
        Profile.objects.create(user=user)
        login(self.request, user)
        return redirect('main')

class LoginUser(LoginView):
    form_class = LoginForm
    template_name = 'html/login.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Авторизация'
        return context

def logout_user(request):
    logout(request)
    next_page = request.GET.get('next')
    if not next_page:
        next_page = '/'
    return redirect(next_page)

def profile_view(request, id):
    user = get_object_or_404(User, id=id)
    # Только первая порция постов автора, остальные фронт подгружает через user_posts_api
    page = get_feed_page(
        request.user,
        queryset=Post.objects.get_user_vote(request.user).filter(author_id=id),
    )
    context = {
        'user': user,
        'posts': page['posts'],
        'has_more': page['has_more'],
        'next_cursor': page['next_cursor'],
    }
    return render(request, 'html/profile.html', context)

@require_GET
def user_posts_api(request, id):
    """GET /api/users/<id>/posts/?cursor=<next_cursor>&limit=<n> — следующая порция постов пользователя."""
    if not User.objects.filter(id=id).exists():
        return JsonResponse({"error": "Пользователь не найден"}, status=404)
    try:
        page = get_feed_page(
            request.user,
            cursor=request.GET.get('cursor') or None,
            limit=get_page_size(request.GET.get('limit')),
            queryset=Post.objects.get_user_vote(request.user).filter(author_id=id),
        )
    except (InvalidCursor, ValueError) as e:
        return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({
        "posts": [serialize_post(p) for p in page['posts']],
        "has_more": page['has_more'],
        "next_cursor": page['next_cursor'],
    })


def error_404_view(request, exception):
    context = {
        'message': 'Похоже, страница, которую вы ищете, не существует...',
        'error_code': '404 - Not Found',
    }

    return render(
        request,
        'html/error_page.html',
        status=404,
        context=context
    )

@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )
        if form.is_valid():
            form.save()
            return redirect('edit_profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request,'html/edit_profile.html',{'form': form})

@require_POST
def post_vote_api(request,post_id):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error":"Пользователь не авторизован"},
            status=401
        )
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse(
            {"error":"Некорректный JSON"},
            status=400
        )
    value = data.get('value')
    if type(value) != int or value not in (-1,1):
        return JsonResponse(
            {"error":"Неправильное значение для value"},
            status=400
        )
    if not Post.objects.filter(id=post_id).exists():
        return JsonResponse(
            {"error":"Указанного поста не существует"},
            status=404
        )
    try:
        result = post_vote(user=request.user, post_id=post_id, sel_value=value)
    except Exception as e:
        return JsonResponse(
            {"error": str(e)},
            status=400
        )
    return JsonResponse({
        "score": result["score"],
        "value": result["value"]
    })

@require_POST
def comment_vote_api(request,comment_id):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error":"Пользователь не авторизован"},
            status=401
        )
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse(
            {"error":"Некорректный JSON"},
            status=400
        )
    value = data.get('value')
    if type(value) != int or value not in (-1,1):
        return JsonResponse(
            {"error":"Неправильное значение для value"},
            status=400
        )
    if not Comment.objects.filter(id=comment_id).exists():
        return JsonResponse(
            {"error":"Указанного поста не существует"},
            status=404
        )
    try:
        result = comment_vote(user=request.user, comment_id=comment_id, sel_value=value)
    except Exception as e:
        return JsonResponse(
            {"error": str(e)},
            status=400
        )
    return JsonResponse({
        "score": result["score"],
        "value": result["value"]
    })