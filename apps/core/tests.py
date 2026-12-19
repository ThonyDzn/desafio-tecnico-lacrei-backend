"""
Security and Error Handling Tests.
"""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.consultas.models import Consulta
from apps.profissionais.models import Profissional

User = get_user_model()


class SecurityErrorTestCase(APITestCase):
    """Test cases for security and error handling."""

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

        self.consulta = Consulta.objects.create(
            data="2026-02-15", profissional=self.profissional
        )

    def _get_auth_header(self, token):
        """Return authorization header."""
        return {"HTTP_AUTHORIZATION": f"Token {token}"}

    # === AUTHENTICATION TESTS (401) ===
    def test_all_endpoints_require_authentication(self):
        """Test all endpoints return 401 without authentication."""
        endpoints = [
            ("GET", "/api/v1/profissionais/"),
            ("POST", "/api/v1/profissionais/"),
            ("GET", f"/api/v1/profissionais/{self.profissional.id}/"),
            ("PUT", f"/api/v1/profissionais/{self.profissional.id}/"),
            ("PATCH", f"/api/v1/profissionais/{self.profissional.id}/"),
            ("DELETE", f"/api/v1/profissionais/{self.profissional.id}/"),
            ("GET", "/api/v1/consultas/"),
            ("POST", "/api/v1/consultas/"),
            ("GET", f"/api/v1/consultas/{self.consulta.id}/"),
            ("PUT", f"/api/v1/consultas/{self.consulta.id}/"),
            ("PATCH", f"/api/v1/consultas/{self.consulta.id}/"),
            ("DELETE", f"/api/v1/consultas/{self.consulta.id}/"),
        ]

        for method, url in endpoints:
            if method == "GET":
                response = self.client.get(url)
            elif method == "POST":
                response = self.client.post(url, {}, format="json")
            elif method == "PUT":
                response = self.client.put(url, {}, format="json")
            elif method == "PATCH":
                response = self.client.patch(url, {}, format="json")
            elif method == "DELETE":
                response = self.client.delete(url)

            self.assertEqual(
                response.status_code,
                status.HTTP_401_UNAUTHORIZED,
                f"{method} {url} should return 401",
            )

    def test_invalid_token_returns_401(self):
        """Test invalid token returns 401."""
        response = self.client.get(
            "/api/v1/profissionais/", **self._get_auth_header("invalid-token")
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # === PERMISSION TESTS (403) ===
    def test_regular_user_cannot_delete_profissional(self):
        """Test non-admin user cannot delete professional (403)."""
        response = self.client.delete(
            f"/api/v1/profissionais/{self.profissional.id}/",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_regular_user_can_read_profissional(self):
        """Test non-admin user can read professional (200)."""
        response = self.client.get(
            f"/api/v1/profissionais/{self.profissional.id}/",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_regular_user_can_create_profissional(self):
        """Test non-admin user can create professional (201)."""
        data = {
            "nome_social": "Dr. Novo",
            "profissao": "Neurologista",
            "endereco": "Rua Nova, 100",
            "contato": "(11) 91111-1111",
        }
        response = self.client.post(
            "/api/v1/profissionais/",
            data,
            format="json",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_regular_user_can_update_profissional(self):
        """Test non-admin user can update professional (200)."""
        response = self.client.patch(
            f"/api/v1/profissionais/{self.profissional.id}/",
            {"contato": "(11) 99999-8888"},
            format="json",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_regular_user_can_manage_consultas(self):
        """Test non-admin user can CRUD appointments (200/201/204)."""
        # Create
        response = self.client.post(
            "/api/v1/consultas/",
            {"data": "2026-03-01", "profissional": str(self.profissional.id)},
            format="json",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        consulta_id = response.data["id"]

        # Read
        response = self.client.get(
            f"/api/v1/consultas/{consulta_id}/",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Update
        response = self.client.patch(
            f"/api/v1/consultas/{consulta_id}/",
            {"data": "2026-03-05"},
            format="json",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Delete
        response = self.client.delete(
            f"/api/v1/consultas/{consulta_id}/",
            **self._get_auth_header(self.user_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    # === VALIDATION ERROR TESTS (400) ===
    def test_create_profissional_missing_fields(self):
        """Test creating professional with missing required fields returns 400."""
        response = self.client.post(
            "/api/v1/profissionais/",
            {"nome_social": "Dr. Test"},  # Missing profissao, endereco, contato
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_profissional_empty_strings(self):
        """Test creating professional with empty strings returns 400."""
        response = self.client.post(
            "/api/v1/profissionais/",
            {"nome_social": "", "profissao": "", "endereco": "", "contato": ""},
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_profissional_exceeds_max_length(self):
        """Test creating professional with fields exceeding max length returns 400."""
        response = self.client.post(
            "/api/v1/profissionais/",
            {
                "nome_social": "A" * 256,  # Exceeds 255
                "profissao": "Médica",
                "endereco": "Rua Teste",
                "contato": "(11) 99999-9999",
            },
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_consulta_invalid_date_format(self):
        """Test creating appointment with invalid date format returns 400."""
        response = self.client.post(
            "/api/v1/consultas/",
            {
                "data": "15-02-2026",  # Wrong format
                "profissional": str(self.profissional.id),
            },
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_consulta_missing_profissional(self):
        """Test creating appointment without professional returns 400."""
        response = self.client.post(
            "/api/v1/consultas/",
            {"data": "2026-02-15"},
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_create_consulta_invalid_profissional_id(self):
        """Test creating appointment with invalid professional UUID returns 400."""
        response = self.client.post(
            "/api/v1/consultas/",
            {"data": "2026-02-15", "profissional": "not-a-uuid"},
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_update_profissional_invalid_data(self):
        """Test updating professional with invalid data returns 400."""
        response = self.client.put(
            f"/api/v1/profissionais/{self.profissional.id}/",
            {
                "nome_social": "",  # Empty
                "profissao": "Médica",
                "endereco": "Rua Teste",
                "contato": "(11) 99999-9999",
            },
            format="json",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_filter_consultas_invalid_uuid(self):
        """Test filtering appointments with invalid UUID returns 400."""
        response = self.client.get(
            "/api/v1/consultas/?profissional_id=invalid",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    # === EDGE CASES ===
    def test_pagination_works(self):
        """Test pagination returns correct structure."""
        # Create 25 professionals to exceed page size (20)
        for i in range(25):
            Profissional.objects.create(
                nome_social=f"Profissional {i}",
                profissao="Médico",
                endereco=f"Rua {i}",
                contato=f"(11) 99999-{i:04d}",
            )

        response = self.client.get(
            "/api/v1/profissionais/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 26)  # 25 + 1 from setUp
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 20)  # Default page size

    def test_pagination_second_page(self):
        """Test accessing second page of pagination."""
        # Create 25 professionals
        for i in range(25):
            Profissional.objects.create(
                nome_social=f"Profissional {i}",
                profissao="Médico",
                endereco=f"Rua {i}",
                contato=f"(11) 99999-{i:04d}",
            )

        response = self.client.get(
            "/api/v1/profissionais/?page=2",
            **self._get_auth_header(self.admin_token_obj.key),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 6)  # 26 - 20 = 6
        self.assertIsNone(response.data["next"])
        self.assertIsNotNone(response.data["previous"])

    def test_ordering_by_created_at_desc(self):
        """Test professionals ordered by created_at descending."""
        Profissional.objects.create(
            nome_social="Primeiro",
            profissao="Médico",
            endereco="Rua 1",
            contato="(11) 99999-0001",
        )
        Profissional.objects.create(
            nome_social="Segundo",
            profissao="Médico",
            endereco="Rua 2",
            contato="(11) 99999-0002",
        )

        response = self.client.get(
            "/api/v1/profissionais/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        # Most recent first (p2, then p1, then setUp professional)
        self.assertEqual(results[0]["nome_social"], "Segundo")
        self.assertEqual(results[1]["nome_social"], "Primeiro")

    def test_consultas_ordering_by_date_desc(self):
        """Test appointments ordered by date descending."""
        Consulta.objects.create(data="2026-01-15", profissional=self.profissional)
        Consulta.objects.create(data="2026-03-15", profissional=self.profissional)
        Consulta.objects.create(data="2026-02-15", profissional=self.profissional)

        response = self.client.get(
            "/api/v1/consultas/", **self._get_auth_header(self.admin_token_obj.key)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        # Most recent date first (there are 4 total including setUp)
        self.assertEqual(results[0]["data"], "2026-03-15")
        self.assertEqual(results[1]["data"], "2026-02-15")
        # The setUp created one with 2026-02-15, so it could be at index 2 or 3
        dates = [r["data"] for r in results]
        self.assertIn("2026-01-15", dates)
        self.assertIn("2026-02-15", dates)

    def test_response_content_type_json(self):
        """Test all responses have application/json content type."""
        endpoints = [
            "/api/v1/profissionais/",
            "/api/v1/consultas/",
        ]
        for url in endpoints:
            response = self.client.get(
                url, **self._get_auth_header(self.admin_token_obj.key)
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn("application/json", response["Content-Type"])
