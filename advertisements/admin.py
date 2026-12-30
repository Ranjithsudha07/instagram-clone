from django.contrib import admin
from .models import AdvertisementEvent, Campaign, ExternalAdvertisementEvent
admin.site.register([Campaign, AdvertisementEvent, ExternalAdvertisementEvent])
