from django import forms
from .models import Comment, Post, Story
class PostForm(forms.ModelForm):
    class Meta:
        model = Post; fields = ("image", "video", "caption", "hashtags")
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment; fields = ("body",)
class StoryForm(forms.ModelForm):
    class Meta:
        model = Story; fields = ("image", "caption")
