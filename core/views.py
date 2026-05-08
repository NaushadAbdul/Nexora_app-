from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .forms import CustomUserCreationForm
from .models import Post, Profile, Comment, Like, Follow

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('feed')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def feed_view(request):
    # Show posts from followed users and own posts
    following_users = Follow.objects.filter(follower=request.user).values_list('following', flat=True)
    posts = Post.objects.filter(author__in=list(following_users) + [request.user.id]).order_by('-created_at')
    
    # Suggest users that the current user is NOT already following
    suggested_users = User.objects.exclude(id__in=list(following_users) + [request.user.id])[:5]
    
    followed_ids = list(following_users)
        
    return render(request, 'core/feed.html', {
        'posts': posts, 
        'followed_ids': followed_ids,
        'suggested_users': suggested_users
    })

@login_required
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user).order_by('-created_at')
    is_following = Follow.objects.filter(follower=request.user, following=user).exists()
    
    context = {
        'profile_user': user,
        'posts': posts,
        'is_following': is_following,
    }
    return render(request, 'core/profile.html', context)

@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')
        video = request.FILES.get('video')
        if content or image or video:
            Post.objects.create(author=request.user, content=content, image=image, video=video)
    return redirect('feed')

@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    return render(request, 'core/post_detail.html', {'post': post})

@login_required
def toggle_like(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if not created:
            like.delete()
            liked = False
        else:
            liked = True
        return JsonResponse({'liked': liked, 'like_count': post.likes.count()})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def toggle_follow(request, user_id):
    if request.method == 'POST':
        user_to_follow = get_object_or_404(User, id=user_id)
        if user_to_follow == request.user:
            return JsonResponse({'error': 'Cannot follow yourself'}, status=400)
            
        follow, created = Follow.objects.get_or_create(follower=request.user, following=user_to_follow)
        if not created:
            follow.delete()
            is_following = False
        else:
            is_following = True
            
        followers_count = user_to_follow.followers.count()
        return JsonResponse({'is_following': is_following, 'followers_count': followers_count})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        content = request.POST.get('content')
        if content:
            comment = Comment.objects.create(post=post, author=request.user, content=content)
            return JsonResponse({
                'success': True,
                'author': comment.author.username,
                'content': comment.content,
                'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M')
            })
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def update_profile_picture(request):
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        request.user.profile.profile_picture = request.FILES['profile_picture']
        request.user.profile.save()
        return JsonResponse({'success': True, 'url': request.user.profile.profile_picture.url})
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author == request.user:
        post.delete()
    return redirect('feed')

@login_required
def discover_view(request):
    users = User.objects.exclude(id=request.user.id).order_by('-date_joined')
    followed_ids = Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    return render(request, 'core/discover.html', {
        'users': users,
        'followed_ids': list(followed_ids)
    })
