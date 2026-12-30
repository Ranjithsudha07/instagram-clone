from django.contrib.auth.models import User
from django.db import models
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    bio = models.TextField(blank=True, max_length=500)
    age_range = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=80, blank=True)
    city = models.CharField(max_length=80, blank=True)
    interests = models.CharField(max_length=250, blank=True)
    is_private = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.user.username
