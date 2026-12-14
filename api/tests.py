from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Movie


class MovieOwnershipTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.alice = user_model.objects.create_user("alice", password="test-password")
        self.bob = user_model.objects.create_user("bob", password="test-password")
        self.staff = user_model.objects.create_user(
            "staff", password="test-password", is_staff=True
        )
        self.movie = Movie.objects.create(
            name="Example", description="Test", year=2024, rating=5, owner=self.alice
        )
        self.client = APIClient()

    def test_anonymous_requests_require_authentication(self):
        self.assertIn(self.client.get("/api/movies/").status_code, (401, 403))
        self.assertIn(
            self.client.post("/api/movies/", {"name": "No", "description": "No", "year": 2024, "rating": 1}).status_code,
            (401, 403),
        )

    def test_create_assigns_owner_from_authentication(self):
        self.client.force_authenticate(user=self.bob)
        response = self.client.post(
            "/api/movies/", {"name": "New", "description": "Test", "year": 2025, "rating": 4}
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Movie.objects.get(pk=response.data["pk"]).owner_id, self.bob.pk)
        self.assertNotIn("owner", response.data)

    def test_other_user_cannot_update_or_delete_movie(self):
        self.client.force_authenticate(user=self.bob)
        path = f"/api/movies/{self.movie.pk}"
        self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(
            self.client.put(path, {"name": "Changed", "description": "Test", "year": 2024, "rating": 1}).status_code,
            403,
        )
        self.assertEqual(self.client.delete(path).status_code, 403)
        self.movie.refresh_from_db()
        self.assertEqual(self.movie.name, "Example")

    def test_owner_can_update_and_delete_movie(self):
        self.client.force_authenticate(user=self.alice)
        path = f"/api/movies/{self.movie.pk}"
        self.assertEqual(
            self.client.put(path, {"name": "Changed", "description": "Test", "year": 2024, "rating": 5}).status_code,
            200,
        )
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertFalse(Movie.objects.filter(pk=self.movie.pk).exists())

    def test_staff_can_manage_legacy_unowned_movie(self):
        legacy = Movie.objects.create(name="Legacy", description="Old", year=2020, rating=3)
        self.client.force_authenticate(user=self.bob)
        self.assertEqual(self.client.delete(f"/api/movies/{legacy.pk}").status_code, 403)
        self.client.force_authenticate(user=self.staff)
        self.assertEqual(self.client.delete(f"/api/movies/{legacy.pk}").status_code, 204)
