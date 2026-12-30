from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.shortcuts import render
from advertisements.models import AdvertisementEvent, Campaign
from feed.models import Post, Story
@staff_member_required
def index(request):
    return render(request, "dashboard/index.html", {"users": User.objects.count(), "posts": Post.objects.count(), "stories": Story.objects.count(), "campaigns": Campaign.objects.count(), "events": AdvertisementEvent.objects.count()})
