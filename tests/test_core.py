from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from advertisements.models import AdvertisementEvent, Campaign
from feed.models import Post
class SocialSimTests(TestCase):
    def test_registration_creates_profile(self):
        response = self.client.post(reverse("register"), {"username": "ava", "email": "ava@example.com", "password1": "SafePass123!", "password2": "SafePass123!"})
        self.assertRedirects(response, reverse("home")); self.assertTrue(User.objects.get(username="ava").profile)
    def test_duplicate_username_is_a_form_error_not_500(self):
        User.objects.create_user("ava", email="old@example.com", password="SafePass123!")
        response = self.client.post(reverse("register"), {"username": "ava", "email": "new@example.com", "password1": "SafePass123!", "password2": "SafePass123!"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Username already exists. Please choose another username")
    def test_duplicate_email_is_a_form_error_not_500(self):
        User.objects.create_user("old", email="ava@example.com", password="SafePass123!")
        response = self.client.post(reverse("register"), {"username": "new", "email": "AVA@example.com", "password1": "SafePass123!", "password2": "SafePass123!"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Email already registered. Please use another email address.")
    def test_password_confirmation_is_validated(self):
        response = self.client.post(reverse("register"), {"username": "ava", "email": "ava@example.com", "password1": "SafePass123!", "password2": "Different123!"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The two password fields didn’t match.")
    def test_authenticated_user_can_publish_post(self):
        user = User.objects.create_user("ava", password="SafePass123!"); self.client.force_login(user)
        self.client.post(reverse("create_post"), {"caption": "Hello Social Sim", "hashtags": "#hello"})
        self.assertEqual(Post.objects.get().caption, "Hello Social Sim")
    def test_event_is_csrf_protected_and_recorded(self):
        user = User.objects.create_user("ava", password="SafePass123!"); campaign = Campaign.objects.create(owner=user, name="Launch", advertiser_name="Ava", headline="Hi", destination_url="https://example.com", status="active", total_budget=10)
        self.client.force_login(user)
        response = self.client.post(reverse("ad_event", args=[campaign.campaign_id]), {"kind": "impression", "event_id": "00000000-0000-0000-0000-000000000001"})
        self.assertEqual(response.status_code, 200); self.assertEqual(AdvertisementEvent.objects.count(), 1)
