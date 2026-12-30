from django.contrib import admin
from .models import Comment, Follow, Like, Post, SavedPost, Story
admin.site.register([Post, Comment, Like, Follow, SavedPost, Story])
