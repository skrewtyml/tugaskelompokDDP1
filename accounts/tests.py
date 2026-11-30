from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()
PASSWORD = "kata-sandi-aman-123"


class AuthFlowTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(reverse("register"), {
            "first_name": "Budi",
            "email": "Budi@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        })
        self.assertRedirects(response, reverse("home"))
        user = User.objects.get(email="budi@example.com")
        self.assertEqual(user.username, "budi@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user("a@example.com", "a@example.com", PASSWORD)
        response = self.client.post(reverse("register"), {
            "first_name": "Ani",
            "email": "A@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(email="a@example.com").count(), 1)

    def test_login_then_logout(self):
        User.objects.create_user("a@example.com", "a@example.com", PASSWORD)
        response = self.client.post(
            reverse("login"), {"username": "A@example.com", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("home"))
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_rejects_get(self):
        user = User.objects.create_user("a@example.com", "a@example.com", PASSWORD)
        self.client.force_login(user)
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)