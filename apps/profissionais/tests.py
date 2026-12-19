"""
Tests for Healthcare Professionals API.
"""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.consultas.models import Consulta
from apps.profissionais.models import Profissional

User = get_user_model()


class ProfissionalAPITestCase(APITestCase):
    """Test cases for Profissional CRUD operations."""

    def setUp(self):
        """Set up test data."""
        self.admin_user = User.objects.create_superuser(
            "admin", "admin@test.com", "admin123"
        )
        self.regular_user = User.objects.create_user("user", "user@test.com", "user123")

        # Create tokens
        from rest_framework.authtoken.models import Token

        self.admin_token_obj, _ = Token.objects.get_or_create(user=self.admin_user)
        self.user_token_obj, _ = Token.objects.get_or_create(user=self.regular_user)

        self.profissional_data = {
            "nome_social": "Dra. Maria Silva",
            "profissao": "Médica Clínica Geral",
            "endereco": "Rua das Flores, 123 - São Paulo/SP",
            "contato": "(11) 99999-9999",
        }

    def _get_auth_header(self, token):
        """Return authorization header."""
        return {"HTTP_AUTHORIZATION": f"Token {token}"}

    # === LIST ===
    def test_list_profissionais_authenticated(self):
        """Test listing professionals with valid token."""
        Profissional.objects.create(**self.profissional_data)
        response = self.client.get(
            "/api/v1/profissionais/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_list_profissionais_unauthenticated(self):
        """Test listing professionals without token returns 401."""
        response = self.client.get("/api/v1/profissionais/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # === CREATE ===
    def test_create_profissional_authenticated(self):
        """Test creating professional with valid token."""
        response = self.client.post(
            "/api/v1/profissionais/",
            self.profissional_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data["nome_social"], self.profissional_data["nome_social"]
        )
        self.assertIn("id", response.data)
        self.assertIn("created_at", response.data)
        self.assertIn("updated_at", response.data)

    def test_create_profissional_invalid_data(self):
        """Test creating professional with missing required fields returns 400."""
        invalid_data = {"nome_social": "Dr. Test"}  # Missing required fields
        response = self.client.post(
            "/api/v1/profissionais/",
            invalid_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_profissional_unauthenticated(self):
        """Test creating professional without token returns 401."""
        response = self.client.post(
            "/api/v1/profissionais/", self.profissional_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # === RETRIEVE ===
    def test_retrieve_profissional_authenticated(self):
        """Test retrieving a professional with valid token."""
        profissional = Profissional.objects.create(**self.profissional_data)
        response = self.client.get(
            f"/api/v1/profissionais/{profissional.id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(profissional.id))
        self.assertEqual(
            response.data["nome_social"], self.profissional_data["nome_social"]
        )

    def test_retrieve_profissional_not_found(self):
        """Test retrieving non-existent professional returns 404."""
        fake_id = "550e8400-e29b-41d4-a716-446655440000"
        response = self.client.get(
            f"/api/v1/profissionais/{fake_id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # === UPDATE ===
    def test_update_profissional_full(self):
        """Test full update (PUT) of professional."""
        profissional = Profissional.objects.create(**self.profissional_data)
        updated_data = {
            "nome_social": "Dra. Maria Silva Santos",
            "profissao": "Médica Clínica Geral",
            "endereco": "Rua das Flores, 123 - São Paulo/SP",
            "contato": "(11) 99999-9999",
        }
        response = self.client.put(
            f"/api/v1/profissionais/{profissional.id}/",
            updated_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["nome_social"], "Dra. Maria Silva Santos")

    def test_partial_update_profissional(self):
        """Test partial update (PATCH) of professional."""
        profissional = Profissional.objects.create(**self.profissional_data)
        patch_data = {"contato": "(11) 98888-8888"}
        response = self.client.patch(
            f"/api/v1/profissionais/{profissional.id}/",
            patch_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["contato"], "(11) 98888-8888")
        self.assertEqual(
            response.data["nome_social"], self.profissional_data["nome_social"]
        )

    # === DELETE ===
    def test_delete_profissional_admin(self):
        """Test deleting professional as admin returns 204."""
        profissional = Profissional.objects.create(**self.profissional_data)
        response = self.client.delete(
            f"/api/v1/profissionais/{profissional.id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Profissional.objects.filter(id=profissional.id).exists())

    def test_delete_profissional_with_consultas_fails(self):
        """Test deleting professional with appointments returns 400."""
        profissional = Profissional.objects.create(**self.profissional_data)
        Consulta.objects.create(data="2026-02-15", profissional=profissional)
        response = self.client.delete(
            f"/api/v1/profissionais/{profissional.id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)
        self.assertTrue(Profissional.objects.filter(id=profissional.id).exists())

    def test_delete_profissional_non_admin_forbidden(self):
        """Test deleting professional as non-admin returns 403."""
        profissional = Profissional.objects.create(**self.profissional_data)
        response = self.client.delete(
            f"/api/v1/profissionais/{profissional.id}/",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
