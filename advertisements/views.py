import uuid
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import CampaignForm
from .integration import get_dm_sim_campaigns, record_dm_sim_event
from .models import AdvertisementEvent, Campaign, ExternalAdvertisementEvent
@login_required
def manage(request):
    form = CampaignForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        campaign = form.save(commit=False); campaign.owner = request.user; campaign.save(); return redirect("ad_manage")
    return render(request, "advertisements/manage.html", {"form": form, "campaigns": request.user.campaigns.order_by("-created_at")})
@login_required
def analytics(request):
    events = AdvertisementEvent.objects.filter(campaign__owner=request.user)
    impressions = events.filter(kind="impression").count(); clicks = events.filter(kind="click").count()
    return render(request, "advertisements/analytics.html", {"campaigns": request.user.campaigns.all(), "impressions": impressions, "clicks": clicks, "reach": events.filter(kind="impression").values("user").distinct().count()})
@login_required
@require_POST
def track_event(request, campaign_id):
    campaign = get_object_or_404(Campaign, campaign_id=campaign_id); kind = request.POST.get("kind", "impression")
    if kind not in dict(AdvertisementEvent.KIND): return JsonResponse({"error": "invalid event"}, status=400)
    try: event_uuid = uuid.UUID(request.POST.get("event_id", ""))
    except ValueError: event_uuid = uuid.uuid4()
    AdvertisementEvent.objects.get_or_create(campaign=campaign, user=request.user, kind=kind, event_id=event_uuid)
    return JsonResponse({"ok": True})
@login_required
def click(request, campaign_id):
    campaign = get_object_or_404(Campaign, campaign_id=campaign_id); AdvertisementEvent.objects.create(campaign=campaign, user=request.user, kind="click"); return redirect(campaign.destination_url)

@login_required
def external_click(request, campaign_id):
    campaign = next((item for item in get_dm_sim_campaigns() if item.campaign_id == campaign_id), None)
    if campaign is None:
        return redirect("home")
    if not record_dm_sim_event(campaign_id, request.user.pk, "click", uuid.uuid4()):
        ExternalAdvertisementEvent.objects.create(campaign_id=campaign_id, user=request.user, kind="click")
    return redirect(campaign.destination_url)

@login_required
@require_POST
def external_event(request, campaign_id):
    kind = request.POST.get("kind", "impression")
    if kind not in dict(AdvertisementEvent.KIND):
        return JsonResponse({"error": "invalid event"}, status=400)
    try:
        event_uuid = uuid.UUID(request.POST.get("event_id", ""))
    except ValueError:
        event_uuid = uuid.uuid4()
    if not record_dm_sim_event(campaign_id, request.user.pk, kind, event_uuid):
        ExternalAdvertisementEvent.objects.get_or_create(campaign_id=campaign_id, user=request.user, kind=kind, event_id=event_uuid)
    return JsonResponse({"ok": True})
