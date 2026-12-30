from django.urls import path
from .views import analytics, click, external_click, external_event, manage, track_event
urlpatterns = [path("", manage, name="ad_manage"), path("analytics/", analytics, name="ad_analytics"), path("<uuid:campaign_id>/event/", track_event, name="ad_event"), path("<uuid:campaign_id>/click/", click, name="ad_click")]
urlpatterns += [path("external/<str:campaign_id>/event/", external_event, name="external_ad_event"), path("external/<str:campaign_id>/click/", external_click, name="external_ad_click")]
