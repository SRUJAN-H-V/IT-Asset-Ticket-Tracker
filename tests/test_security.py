
import unittest
import tempfile
import time

from pathlib import Path
from unittest.mock import patch

from app import app

from database.database import (
    initialize_database,
    get_db_connection
)

from models.user import User
from models.auth import Auth
from models.login_limiter import LoginLimiter


class SecurityTests(unittest.TestCase):

    # =========================
    # TEST DATABASE SETUP
    # =========================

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

        self.password = "SecurityTestPassword123!"

        self.admin_id = User.create(
            "Administrator",
            "admin@example.com",
            "IT",
            "Admin"
        )

        Auth.set_password(
            self.admin_id,
            self.password
        )

        self.employee_id = User.create(
            "Employee",
            "employee@example.com",
            "IT",
            "Employee"
        )

        Auth.set_password(
            self.employee_id,
            self.password
        )


    # =========================
    # AUTHENTICATED TEST CLIENT
    # =========================

    def login_as(self, user_id):

        client = app.test_client()

        with client.session_transaction() as session:

            session["user_id"] = user_id

            session["session_version"] = 1

            session["csrf_token"] = "security-test-token"

        client.environ_base[
            "HTTP_X_CSRF_TOKEN"
        ] = "security-test-token"

        return client


    # =========================
    # ADMINISTRATOR PROTECTION
    # =========================

    def test_last_admin_cannot_be_deleted(self):

        with self.assertRaises(ValueError):

            User.delete(self.admin_id)

        self.assertIsNotNone(
            User.get_by_id(self.admin_id)
        )


    def test_last_admin_cannot_be_demoted(self):

        with self.assertRaises(ValueError):

            User.update(
                self.admin_id,
                "Administrator",
                "admin@example.com",
                "IT",
                "Employee"
            )

        self.assertEqual(
            User.get_by_id(self.admin_id)["role"],
            "Admin"
        )


    def test_admin_without_credentials_not_counted(self):

        User.create(
            "Second Administrator",
            "admin2@example.com",
            "IT",
            "Admin"
        )

        with self.assertRaises(ValueError):

            User.delete(self.admin_id)


    def test_admin_removal_with_backup_account(self):

        backup_id = User.create(
            "Backup Administrator",
            "backup@example.com",
            "IT",
            "Admin"
        )

        Auth.set_password(
            backup_id,
            self.password
        )

        User.delete(self.admin_id)

        self.assertIsNone(
            User.get_by_id(self.admin_id)
        )

        self.assertIsNotNone(
            Auth.authenticate(
                "backup@example.com",
                self.password
            )
        )


    # =========================
    # PASSWORD MANAGEMENT
    # =========================

    def test_admin_can_set_user_password(self):

        client = self.login_as(self.admin_id)

        new_password = "NewEmployeePassword123!"

        response = client.put(
            f"/api/auth/users/{self.employee_id}/password",
            json={
                "password": new_password,
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertIsNotNone(
            Auth.authenticate(
                "employee@example.com",
                new_password
            )
        )


    def test_incorrect_admin_password(self):

        client = self.login_as(self.admin_id)

        response = client.put(
            f"/api/auth/users/{self.employee_id}/password",
            json={
                "password": "NewEmployeePassword123!",
                "admin_password": "IncorrectPassword"
            }
        )

        self.assertEqual(response.status_code, 403)


    def test_employee_cannot_reset_password(self):

        client = self.login_as(self.employee_id)

        response = client.put(
            f"/api/auth/users/{self.admin_id}/password",
            json={
                "password": "NewAdminPassword123!",
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 403)


    def test_short_password_rejected(self):

        client = self.login_as(self.admin_id)

        response = client.put(
            f"/api/auth/users/{self.employee_id}/password",
            json={
                "password": "123",
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_password_reset_invalidates_old_session(self):

        admin = self.login_as(self.admin_id)

        employee = self.login_as(self.employee_id)

        response = admin.put(
            f"/api/auth/users/{self.employee_id}/password",
            json={
                "password": "NewEmployeePassword123!",
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 200)

        response = employee.get("/api/auth/me")

        self.assertEqual(response.status_code, 401)


    def test_password_reset_requires_csrf(self):

        client = self.login_as(self.admin_id)

        client.environ_base.pop(
            "HTTP_X_CSRF_TOKEN",
            None
        )

        response = client.put(
            f"/api/auth/users/{self.employee_id}/password",
            json={
                "password": "NewEmployeePassword123!",
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_admin_own_password_change_logs_out(self):

        client = self.login_as(self.admin_id)

        response = client.put(
            f"/api/auth/users/{self.admin_id}/password",
            json={
                "password": "NewAdminPassword123!",
                "admin_password": self.password
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.get_json()["requires_login"]
        )

        response = client.get("/api/auth/me")

        self.assertEqual(response.status_code, 401)


    # =========================
    # LOGIN RATE LIMITING
    # =========================

    def test_login_attempt_limit(self):

        client = app.test_client()

        client.get("/login")

        with client.session_transaction() as session:

            token = session["csrf_token"]

        data = {
            "email": "admin@example.com",
            "password": "IncorrectPassword",
            "csrf_token": token
        }

        for _ in range(5):

            response = client.post(
                "/login",
                data=data
            )

            self.assertEqual(
                response.status_code,
                401
            )

        response = client.post(
            "/login",
            data=data
        )

        self.assertEqual(response.status_code, 429)


    def test_expired_attempts_removed(self):

        connection = get_db_connection()

        try:

            expired_time = (
                int(time.time()) -
                LoginLimiter.WINDOW_SECONDS -
                10
            )

            for _ in range(5):

                connection.execute(
                    """
                    INSERT INTO login_attempts (
                        email,
                        ip_address,
                        attempted_at
                    )
                    VALUES (?, ?, ?)
                    """,
                    (
                        "admin@example.com",
                        "127.0.0.1",
                        expired_time
                    )
                )

            connection.commit()

        finally:

            connection.close()

        self.assertTrue(
            LoginLimiter.allow_attempt(
                "admin@example.com",
                "127.0.0.1"
            )
        )


    def test_successful_login_clears_attempts(self):

        client = app.test_client()

        client.get("/login")

        with client.session_transaction() as session:

            token = session["csrf_token"]

        response = client.post(
            "/login",
            data={
                "email": "admin@example.com",
                "password": "WrongPassword",
                "csrf_token": token
            }
        )

        self.assertEqual(response.status_code, 401)

        response = client.post(
            "/login",
            data={
                "email": "admin@example.com",
                "password": self.password,
                "csrf_token": token
            }
        )

        self.assertEqual(response.status_code, 302)

        connection = get_db_connection()

        try:

            count = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM login_attempts
                WHERE email = ?
                """,
                ("admin@example.com",)
            ).fetchone()["count"]

            self.assertEqual(count, 0)

        finally:

            connection.close()


    def test_ip_wide_limit(self):

        for index in range(
            LoginLimiter.IP_LIMIT
        ):

            self.assertTrue(
                LoginLimiter.allow_attempt(
                    f"user{index}@example.com",
                    "127.0.0.1"
                )
            )

        self.assertFalse(
            LoginLimiter.allow_attempt(
                "another@example.com",
                "127.0.0.1"
            )
        )


    # =========================
    # SECURITY HEADERS
    # =========================

    def test_security_headers(self):

        client = self.login_as(self.admin_id)

        response = client.get("/dashboard")

        self.assertEqual(
            response.headers.get(
                "X-Frame-Options"
            ),
            "DENY"
        )

        self.assertEqual(
            response.headers.get(
                "X-Content-Type-Options"
            ),
            "nosniff"
        )

        self.assertEqual(
            response.headers.get(
                "Cache-Control"
            ),
            "no-store"
        )


    # =========================
    # LOGOUT SESSION HANDLING
    # =========================

    def test_logout_with_expired_session(self):

        client = app.test_client()

        response = client.post("/logout")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/login")
        )


# =========================
# RUN TESTS DIRECTLY
# =========================

if __name__ == "__main__":

    unittest.main(verbosity=2)
