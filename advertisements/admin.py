from django.contrib import admin
from .models import AdvertisementEvent, Campaign
admin.site.register([Campaign, AdvertisementEvent])
