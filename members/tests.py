from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from club.models import Profile


class MemberTests(TestCase):
    def test_guest_is_redirected_from_dashboard(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_registration_creates_member_profile(self):
        response = self.client.post(reverse("register"), {
            "username": "newmember",
            "first_name": "Test",
            "last_name": "Member",
            "email": "newmember@example.com",
            "password1": "V7#qM3!pL8@z",
            "password2": "V7#qM3!pL8@z",
        })

        self.assertEqual(response.status_code, 302)

        user = get_user_model().objects.get(username="newmember")
        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.role, Profile.Role.MEMBER)