from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import PostForm, CommentForm
from .models import Post, Comment, Category


def feed_view(request):
    """
    Home feed. Supports optional ?category=<slug> filtering, which powers
    the categories in the navbar.
    """
    posts = Post.objects.select_related('author', 'author__profile', 'category') \
                        .prefetch_related('likes', 'comments')

    category_slug = request.GET.get('category')
    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)
        posts = posts.filter(category=active_category)

    paginator = Paginator(posts, 10)  # 10 posts per page keeps the feed snappy
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'categories': Category.objects.all(),
        'active_category': active_category,
        'post_form': PostForm(),  # quick "create post" box at the top of the feed
    }
    return render(request, 'posts/post_list.html', context)


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Post published!')
            return redirect('posts:feed')
        messages.error(request, 'Please fix the errors in your post.')
    else:
        form = PostForm()
    return render(request, 'posts/post_form.html', {'form': form, 'is_edit': False})


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return HttpResponseForbidden("You can't edit someone else's post.")

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated.')
            return redirect('posts:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(request, 'posts/post_form.html', {'form': form, 'is_edit': True, 'post': post})


@login_required
@require_POST
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return HttpResponseForbidden("You can't delete someone else's post.")
    post.delete()
    messages.success(request, 'Post deleted.')
    return redirect('posts:feed')


def post_detail(request, pk):
    """Post detail page: full content + nested comment thread + comment form."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'author__profile', 'category'), pk=pk
    )
    # Only fetch top-level comments; replies are pulled via `comment.replies.all`
    # in the template (nested rendering), keeping the query simple.
    top_level_comments = post.comments.filter(parent__isnull=True).select_related('author', 'author__profile')

    context = {
        'post': post,
        'comments': top_level_comments,
        'comment_form': CommentForm(),
    }
    return render(request, 'posts/post_detail.html', context)


@login_required
@require_POST
def add_comment(request, pk):
    """
    Handles both top-level comments and threaded replies.
    A hidden `parent_id` field in the reply form tells us which comment
    (if any) this is replying to.
    """
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    parent_id = request.POST.get('parent_id') or None

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        if parent_id:
            comment.parent = get_object_or_404(Comment, pk=parent_id, post=post)
        comment.save()

    return redirect('posts:post_detail', pk=post.pk)


@login_required
@require_POST
def toggle_like(request, pk):
    """
    AJAX endpoint used by static/js/main.js to like/unlike a post
    without reloading the page. Returns updated like state + count as JSON.
    """
    post = get_object_or_404(Post, pk=pk)
    like_qs = post.likes.filter(user=request.user)

    if like_qs.exists():
        like_qs.delete()
        liked = False
    else:
        post.likes.create(user=request.user)
        liked = True

    return JsonResponse({'liked': liked, 'like_count': post.like_count()})
