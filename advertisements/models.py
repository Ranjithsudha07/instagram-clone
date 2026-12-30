import uuid
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
class Campaign(models.Model):
    STATUS = [("draft", "Draft"), ("active", "Active"), ("paused", "Paused"), ("ended", "Ended")]
    PLACEMENTS = [(x, x.title()) for x in ("feed", "story", "reels", "explore")]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="campaigns")
    campaign_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=120); advertiser_name = models.CharField(max_length=120)
    headline = models.CharField(max_length=180); description = models.TextField(blank=True)
    image = models.ImageField(upload_to="ads/", blank=True); video = models.FileField(upload_to="ads/videos/", blank=True)
    destination_url = models.URLField(); call_to_action = models.CharField(max_length=30, default="Learn More")
    placement = models.CharField(max_length=20, choices=PLACEMENTS, default="feed")
    target_age_range = models.CharField(max_length=20, blank=True); target_country = models.CharField(max_length=80, blank=True)
    target_state = models.CharField(max_length=80, blank=True); target_city = models.CharField(max_length=80, blank=True); target_interests = models.CharField(max_length=250, blank=True)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2, default=0); total_budget = models.DecimalField(max_digits=10, decimal_places=2, default=0); spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    start_date = models.DateField(default=timezone.now); end_date = models.DateField(null=True, blank=True); status = models.CharField(max_length=10, choices=STATUS, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)
    def eligible(self):
        return self.status == "active" and self.start_date <= timezone.localdate() and (not self.end_date or self.end_date >= timezone.localdate()) and self.spent < self.total_budget
class AdvertisementEvent(models.Model):
    KIND = [("impression", "Impression"), ("click", "Click"), ("view", "Video view"), ("share", "Share")]
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="events")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ad_events")
    kind = models.CharField(max_length=20, choices=KIND); event_id = models.UUIDField(default=uuid.uuid4); created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=("campaign", "user", "kind", "event_id"), name="unique_ad_event")]
        indexes = [models.Index(fields=("campaign", "kind")), models.Index(fields=("user", "kind"))]

class ExternalAdvertisementEvent(models.Model):
    campaign_id = models.CharField(max_length=120)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="external_ad_events")
    kind = models.CharField(max_length=20, choices=AdvertisementEvent.KIND)
    event_id = models.UUIDField(default=uuid.uuid4)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=("campaign_id", "user", "kind", "event_id"), name="unique_external_ad_event")]
        indexes = [models.Index(fields=("campaign_id", "kind")), models.Index(fields=("user", "kind"))]
