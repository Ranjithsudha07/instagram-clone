from django.urls import path
from .views import analytics, click, manage, track_event
urlpatterns = [path("", manage, name="ad_manage"), path("analytics/", analytics, name="ad_analytics"), path("<uuid:campaign_id>/event/", track_event, name="ad_event"), path("<uuid:campaign_id>/click/", click, name="ad_click")]
