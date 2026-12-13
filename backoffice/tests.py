from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from club.models import Profile


class BackofficeAccessTests(TestCase):
    def make_account(self, username, role):
        user = get_user_model().objects.create_user(
            username=username,
            password="Test-only-password-123!",
        )
        Profile.objects.create(user=user, role=role)
        return user

    def test_member_cannot_open_backoffice(self):
        member = self.make_account("testmember", Profile.Role.MEMBER)
        self.client.force_login(member)

        response = self.client.get(reverse("backoffice_home"))
        self.assertEqual(response.status_code, 403)

    def test_owner_cannot_open_backoffice(self):
        owner = self.make_account("testowner", Profile.Role.OWNER)
        self.client.force_login(owner)

        response = self.client.get(reverse("backoffice_home"))
        self.assertEqual(response.status_code, 403)

    def test_power_user_can_open_backoffice(self):
        power_user = self.make_account("testpower", Profile.Role.POWER_USER)
        self.client.force_login(power_user)

        response = self.client.get(reverse("backoffice_home"))
        self.assertEqual(response.status_code, 200)