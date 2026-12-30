from django import forms
from .models import Campaign
class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = ("name", "advertiser_name", "headline", "description", "image", "video", "destination_url", "call_to_action", "placement", "target_age_range", "target_country", "target_state", "target_city", "target_interests", "daily_budget", "total_budget", "start_date", "end_date", "status")
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"}), "end_date": forms.DateInput(attrs={"type": "date"})}
