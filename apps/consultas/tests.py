"""
Tests for Medical Appointments API.
"""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.consultas.models import Consulta
from apps.profissionais.models import Profissional

User = get_user_model()


class ConsultaAPITestCase(APITestCase):
    """Test cases for Consulta CRUD operations."""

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

        # Create a professional for testing
        self.profissional = Profissional.objects.create(
            nome_social="Dra. Maria Silva",
            profissao="Médica Clínica Geral",
            endereco="Rua das Flores, 123 - São Paulo/SP",
            contato="(11) 99999-9999",
        )

        self.consulta_data = {
            "data": "2026-02-15",
            "profissional": str(self.profissional.id),
        }

    def _get_auth_header(self, token):
        """Return authorization header."""
        return {"HTTP_AUTHORIZATION": f"Token {token}"}

    # === LIST ===
    def test_list_consultas_authenticated(self):
        """Test listing appointments with valid token."""
        Consulta.objects.create(data="2026-02-15", profissional=self.profissional)
        response = self.client.get(
            "/api/v1/consultas/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_list_consultas_unauthenticated(self):
        """Test listing appointments without token returns 401."""
        response = self.client.get("/api/v1/consultas/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # === CREATE ===
    def test_create_consulta_authenticated(self):
        """Test creating appointment with valid token."""
        response = self.client.post(
            "/api/v1/consultas/",
            self.consulta_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["data"], self.consulta_data["data"])
        self.assertEqual(response.data["profissional"], str(self.profissional.id))
        self.assertIn("id", response.data)
        self.assertIn("created_at", response.data)
        self.assertIn("updated_at", response.data)

    def test_create_consulta_invalid_data(self):
        """Test creating appointment with missing required fields returns 400."""
        invalid_data = {"data": "2026-02-15"}  # Missing profissional
        response = self.client.post(
            "/api/v1/consultas/",
            invalid_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_consulta_invalid_profissional(self):
        """Test creating appointment with non-existent professional returns 400."""
        invalid_data = {
            "data": "2026-02-15",
            "profissional": "550e8400-e29b-41d4-a716-446655440000",
        }
        response = self.client.post(
            "/api/v1/consultas/",
            invalid_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_consulta_unauthenticated(self):
        """Test creating appointment without token returns 401."""
        response = self.client.post(
            "/api/v1/consultas/", self.consulta_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # === RETRIEVE ===
    def test_retrieve_consulta_authenticated(self):
        """Test retrieving an appointment with valid token."""
        consulta = Consulta.objects.create(
            data="2026-02-15", profissional=self.profissional
        )
        response = self.client.get(
            f"/api/v1/consultas/{consulta.id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(consulta.id))
        self.assertEqual(response.data["data"], "2026-02-15")

    def test_retrieve_consulta_not_found(self):
        """Test retrieving non-existent appointment returns 404."""
        fake_id = "660e8400-e29b-41d4-a716-446655440000"
        response = self.client.get(
            f"/api/v1/consultas/{fake_id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # === UPDATE ===
    def test_update_consulta_full(self):
        """Test full update (PUT) of appointment."""
        consulta = Consulta.objects.create(
            data="2026-02-15", profissional=self.profissional
        )
        updated_data = {"data": "2026-03-10", "profissional": str(self.profissional.id)}
        response = self.client.put(
            f"/api/v1/consultas/{consulta.id}/",
            updated_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"], "2026-03-10")

    def test_partial_update_consulta(self):
        """Test partial update (PATCH) of appointment."""
        consulta = Consulta.objects.create(
            data="2026-02-15", profissional=self.profissional
        )
        patch_data = {"data": "2026-03-15"}
        response = self.client.patch(
            f"/api/v1/consultas/{consulta.id}/",
            patch_data,
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"], "2026-03-15")
        self.assertEqual(response.data["profissional"], str(self.profissional.id))

    # === DELETE ===
    def test_delete_consulta(self):
        """Test deleting appointment returns 204."""
        consulta = Consulta.objects.create(
            data="2026-02-15", profissional=self.profissional
        )
        response = self.client.delete(
            f"/api/v1/consultas/{consulta.id}/",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Consulta.objects.filter(id=consulta.id).exists())

    # === SEARCH/FILTER ===
    def test_filter_consultas_by_profissional_id_with_results(self):
        """Test filtering appointments by professional ID with results."""
        Consulta.objects.create(data="2026-02-15", profissional=self.profissional)
        Consulta.objects.create(data="2026-02-20", profissional=self.profissional)
        response = self.client.get(
            f"/api/v1/consultas/?profissional_id={self.profissional.id}",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 2)

    def test_filter_consultas_by_profissional_id_no_results(self):
        """Test filtering appointments by professional ID with no appointments."""
        response = self.client.get(
            f"/api/v1/consultas/?profissional_id={self.profissional.id}",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_filter_consultas_by_invalid_uuid_format(self):
        """Test filtering appointments with invalid UUID format returns 400."""
        response = self.client.get(
            "/api/v1/consultas/?profissional_id=invalid-uuid",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_filter_consultas_by_nonexistent_profissional(self):
        """Test filtering appointments with valid UUID but non-existent professional."""
        fake_id = "550e8400-e29b-41d4-a716-446655440000"
        response = self.client.get(
            f"/api/v1/consultas/?profissional_id={fake_id}",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_filter_consultas_without_profissional_id(self):
        """Test listing all appointments without filter returns all."""
        Consulta.objects.create(data="2026-02-15", profissional=self.profissional)
        profissional2 = Profissional.objects.create(
            nome_social="Dr. João Santos",
            profissao="Cardiologista",
            endereco="Av. Paulista, 1000 - São Paulo/SP",
            contato="(11) 88888-8888",
        )
        Consulta.objects.create(data="2026-02-20", profissional=profissional2)
        response = self.client.get(
            "/api/v1/consultas/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_filter_consultas_unauthenticated(self):
        """Test filtering appointments without token returns 401."""
        response = self.client.get(
            f"/api/v1/consultas/?profissional_id={self.profissional.id}"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
