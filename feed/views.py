from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CommentForm, PostForm, StoryForm
from .models import Comment, Follow, Like, Post, SavedPost, Story
from advertisements.models import Campaign
from advertisements.integration import get_dm_sim_campaigns
@login_required
def home(request):
    followed = Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    posts = Post.objects.filter(Q(author_id__in=followed) | Q(author=request.user)).select_related("author").prefetch_related("likes", "comments")
    external_sponsored = next(iter(get_dm_sim_campaigns()), None)
    sponsored = external_sponsored or next((campaign for campaign in Campaign.objects.filter(status="active").select_related("owner") if campaign.eligible()), None)
    return render(request, "feed/home.html", {"page": Paginator(posts.order_by("-created_at"), 10).get_page(request.GET.get("page")), "post_form": PostForm(), "comment_form": CommentForm(), "sponsored": sponsored})
@login_required
def create_post(request):
    form = PostForm(request.POST, request.FILES)
    if request.method == "POST" and form.is_valid(): post = form.save(commit=False); post.author = request.user; post.save()
    return redirect("home")
@login_required
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk); like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created: like.delete()
    return redirect(request.POST.get("next") or "home")
@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk); form = CommentForm(request.POST)
    if form.is_valid(): comment = form.save(commit=False); comment.user = request.user; comment.post = post; comment.save()
    return redirect(request.POST.get("next") or "home")
@login_required
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created: follow.delete()
    return redirect("profile", username=username)
@login_required
def saved(request): return render(request, "feed/saved.html", {"posts": Post.objects.filter(savedpost__user=request.user)})
@login_required
def toggle_saved(request, pk):
    post = get_object_or_404(Post, pk=pk); item, created = SavedPost.objects.get_or_create(user=request.user, post=post)
    if not created: item.delete()
    return redirect(request.POST.get("next") or "home")
@login_required
def stories(request):
    form = StoryForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid(): story = form.save(commit=False); story.author = request.user; story.save(); return redirect("stories")
    return render(request, "feed/stories.html", {"stories": Story.objects.all()[:30], "form": form})
def explore(request):
    query = request.GET.get("q", "")
    posts = Post.objects.filter(Q(caption__icontains=query) | Q(hashtags__icontains=query)) if query else Post.objects.all()
    return render(request, "feed/explore.html", {"posts": posts[:30], "query": query})
def post_detail(request, pk): return render(request, "feed/post_detail.html", {"post": get_object_or_404(Post, pk=pk), "comment_form": CommentForm()})
