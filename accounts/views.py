from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from posts.models import Post
from .forms import RegisterForm, ProfileForm, UserUpdateForm
from .models import Follow


def register_view(request):
    """Handles new user sign-up. Auto-logs the user in after successful registration."""
    if request.user.is_authenticated:
        return redirect('posts:feed')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to LokNet, {user.username}!')
            return redirect('posts:feed')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Custom login view (kept simple/explicit rather than Django's generic LoginView,
    so an intern can see exactly how authenticate()+login() work)."""
    if request.user.is_authenticated:
        return redirect('posts:feed')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next') or 'posts:feed'
            return redirect(next_url)
        messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


def profile_view(request, username):
    """Public profile page: bio, avatar, follower/following counts, and their posts."""
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile_user).select_related('author', 'author__profile')

    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()

    context = {
        'profile_user': profile_user,
        'posts': posts,
        'is_following': is_following,
        'follower_count': profile_user.followers.count(),
        'following_count': profile_user.following.count(),
        'post_count': posts.count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile', username=request.user.username)
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)

    return render(request, 'accounts/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
@require_POST
def toggle_follow(request, username):
    """
    AJAX endpoint: follow/unfollow a user without a page reload.
    Returns JSON so main.js can update the button + counters in place.
    """
    target_user = get_object_or_404(User, username=username)

    if target_user == request.user:
        return JsonResponse({'error': "You can't follow yourself."}, status=400)

    follow_obj = Follow.objects.filter(follower=request.user, following=target_user)
    if follow_obj.exists():
        follow_obj.delete()
        following = False
    else:
        Follow.objects.create(follower=request.user, following=target_user)
        following = True

    return JsonResponse({
        'following': following,
        'follower_count': target_user.followers.count(),
    })


def user_list_view(request):
    """'Discover people' page - lists all users so followers/following is easy to demo."""
    users = User.objects.select_related('profile').exclude(id=request.user.id if request.user.is_authenticated else -1)
    return render(request, 'accounts/user_list.html', {'users': users})
