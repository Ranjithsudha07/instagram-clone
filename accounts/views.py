from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProfileForm, RegistrationForm
from .models import UserProfile
def register(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        try:
            with transaction.atomic():
                user = form.save()
                UserProfile.objects.get_or_create(user=user)
        except IntegrityError:
            form.add_error("username", "Username already exists. Please choose another username")
        else:
            login(request, user)
            return redirect("home")
    return render(request, "accounts/register.html", {"form": form})
@login_required
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile", username=request.user.username)
    return render(request, "accounts/edit_profile.html", {"form": form})
def profile(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, "accounts/profile.html", {"profile_user": user, "posts": user.posts.all()[:12]})
