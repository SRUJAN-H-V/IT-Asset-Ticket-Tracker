
import unittest
import tempfile
import re

from pathlib import Path
from unittest.mock import patch

from app import app

from database.database import (
    initialize_database,
    get_db_connection
)

from models.user import User
from models.auth import Auth


class AuthenticationTests(unittest.TestCase):

    def setUp(self):

        temp_dir = tempfile.TemporaryDirectory()

        self.addCleanup(temp_dir.cleanup)

        db_patch = patch(
            "database.database.DATABASE_PATH",
            Path(temp_dir.name) / "test.db"
        )

        db_patch.start()

        self.addCleanup(db_patch.stop)

        initialize_database()

        self.client = app.test_client()

        self.password = "AuthenticationTest123!"

        self.admin_id = User.create(
            "Test Administrator",
            "admin@example.com",
            "IT",
            "Admin"
        )

        Auth.set_password(
            self.admin_id,
            self.password
        )


    def login(self, password=None):

        response = self.client.get("/login")

        token = re.search(
            rb'name="csrf_token"\s+value="([^"]+)"',
            response.data
        ).group(1).decode()

        return self.client.post(
            "/login",
            data={
                "email": "admin@example.com",
                "password": (
                    password
                    if password is not None
                    else self.password
                ),
                "csrf_token": token
            }
        )


    def test_login_page(self):

        response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)


    def test_unauthenticated_dashboard(self):

        response = self.client.get("/dashboard")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/login")
        )


    def test_unauthenticated_api(self):

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 401)


    def test_valid_login(self):

        response = self.login()

        self.assertEqual(response.status_code, 302)

        response = self.client.get("/dashboard")

        self.assertEqual(response.status_code, 200)


    def test_invalid_password(self):

        response = self.login("incorrect-password")

        self.assertEqual(response.status_code, 401)


    def test_password_hash_storage(self):

        connection = get_db_connection()

        try:

            account = connection.execute(
                """
                SELECT password_hash
                FROM user_credentials
                WHERE user_id = ?
                """,
                (self.admin_id,)
            ).fetchone()

            self.assertNotEqual(
                account["password_hash"],
                self.password
            )

        finally:

            connection.close()


    def test_credentials_not_exposed(self):

        self.login()

        response = self.client.get(
            f"/users/{self.admin_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "password_hash",
            response.get_json()
        )


    def test_session_information(self):

        self.login()

        response = self.client.get("/api/auth/me")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["role"],
            "Admin"
        )


    def test_missing_csrf_token(self):

        self.login()

        response = self.client.post(
            "/users",
            json={}
        )

        self.assertEqual(response.status_code, 400)


    def test_login_requires_csrf(self):

        response = self.client.post(
            "/login",
            data={
                "email": "admin@example.com",
                "password": self.password
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_logout(self):

        self.login()

        with self.client.session_transaction() as session:

            token = session["csrf_token"]

        response = self.client.post(
            "/logout",
            data={
                "csrf_token": token
            }
        )

        self.assertEqual(response.status_code, 302)

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 401)


    def test_password_reset_invalidates_session(self):

        self.login()

        Auth.set_password(
            self.admin_id,
            "NewAuthenticationPassword123!"
        )

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 401)


    def test_non_admin_access_restricted(self):

        employee_id = User.create(
            "Test Employee",
            "employee@example.com",
            "IT",
            "Employee"
        )

        Auth.set_password(
            employee_id,
            self.password
        )

        with self.client.session_transaction() as session:

            session["user_id"] = employee_id

            session["session_version"] = 1

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":

    unittest.main(verbosity=2)
