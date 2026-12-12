
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from app import app
from database.database import initialize_database

from models.user import User
from models.auth import Auth
from models.asset import Asset
from models.ticket import Ticket


class RBACTests(unittest.TestCase):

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


        self.admin_id = self.create_account(
            "Administrator",
            "admin@example.com",
            "Admin"
        )

        self.employee_id = self.create_account(
            "Employee One",
            "employee1@example.com",
            "Employee"
        )

        self.other_employee_id = self.create_account(
            "Employee Two",
            "employee2@example.com",
            "Employee"
        )

        self.technician_id = self.create_account(
            "Technician One",
            "tech1@example.com",
            "Technician"
        )

        self.other_technician_id = self.create_account(
            "Technician Two",
            "tech2@example.com",
            "Technician"
        )


        self.asset_id = Asset.create(
            "ASSET-001",
            "Laptop",
            "Dell",
            "Latitude",
            "SERIAL-001",
            "Assigned",
            "2025-01-01",
            self.employee_id
        )

        self.other_asset_id = Asset.create(
            "ASSET-002",
            "Laptop",
            "HP",
            "EliteBook",
            "SERIAL-002",
            "Assigned",
            "2025-01-01",
            self.other_employee_id
        )


        self.ticket_id = Ticket.create(
            "Wi-Fi Issue",
            "Cannot connect",
            "High",
            "Assigned",
            self.employee_id,
            self.asset_id,
            self.technician_id
        )

        self.other_ticket_id = Ticket.create(
            "Display Issue",
            "Monitor flickering",
            "Medium",
            "Assigned",
            self.other_employee_id,
            self.other_asset_id,
            self.other_technician_id
        )


    def create_account(self, name, email, role):

        user_id = User.create(
            name,
            email,
            "IT",
            role
        )

        Auth.set_password(
            user_id,
            "RBACTestPassword123!"
        )

        return user_id


    def login_as(self, user_id):

        client = app.test_client()

        with client.session_transaction() as session:

            session["user_id"] = user_id
            session["session_version"] = 1
            session["csrf_token"] = "rbac-test-token"

        client.environ_base[
            "HTTP_X_CSRF_TOKEN"
        ] = "rbac-test-token"

        return client


    # =========================
    # ADMIN PERMISSIONS
    # =========================

    def test_admin_dashboard(self):

        client = self.login_as(self.admin_id)

        self.assertEqual(
            client.get("/dashboard").status_code,
            200
        )


    def test_admin_full_ticket_access(self):

        client = self.login_as(self.admin_id)

        response = client.get("/tickets")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.get_json()), 2)


    def test_admin_cannot_delete_self(self):

        client = self.login_as(self.admin_id)

        response = client.delete(
            f"/users/{self.admin_id}"
        )

        self.assertEqual(response.status_code, 403)


    def test_admin_cannot_demote_self(self):

        client = self.login_as(self.admin_id)

        response = client.put(
            f"/users/{self.admin_id}",
            json={
                "name": "Administrator",
                "email": "admin@example.com",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 403)


    # =========================
    # EMPLOYEE PERMISSIONS
    # =========================

    def test_employee_workspace(self):

        client = self.login_as(self.employee_id)

        response = client.get("/workspace")

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            b"Tickets Assigned to Me",
            response.data
        )


    def test_employee_dashboard_redirect(self):

        client = self.login_as(self.employee_id)

        response = client.get("/dashboard")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/workspace")
        )


    def test_employee_home_redirect(self):

        client = self.login_as(self.employee_id)

        response = client.get("/")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/workspace")
        )


    def test_employee_cannot_access_admin_apis(self):

        client = self.login_as(self.employee_id)

        endpoints = [
            "/users",
            "/assets",
            "/tickets",
            "/api/dashboard"
        ]

        for endpoint in endpoints:

            with self.subTest(endpoint=endpoint):

                self.assertEqual(
                    client.get(endpoint).status_code,
                    403
                )


    def test_employee_cannot_create_user(self):

        client = self.login_as(self.employee_id)

        response = client.post(
            "/users",
            json={}
        )

        self.assertEqual(response.status_code, 403)


    def test_employee_only_own_assets(self):

        client = self.login_as(self.employee_id)

        response = client.get(
            "/api/workspace/assets"
        )

        self.assertEqual(response.status_code, 200)

        assets = response.get_json()

        self.assertEqual(len(assets), 1)

        self.assertEqual(
            assets[0]["asset_id"],
            self.asset_id
        )


    def test_employee_only_own_tickets(self):

        client = self.login_as(self.employee_id)

        response = client.get(
            "/api/workspace/tickets"
        )

        self.assertEqual(response.status_code, 200)

        tickets = response.get_json()

        self.assertEqual(len(tickets), 1)

        self.assertEqual(
            tickets[0]["ticket_id"],
            self.ticket_id
        )


    def test_employee_create_ticket(self):

        client = self.login_as(self.employee_id)

        response = client.post(
            "/api/workspace/tickets",
            json={
                "title": "New Issue",
                "description": "Laptop is slow",
                "priority": "Medium",
                "asset_id": self.asset_id
            }
        )

        self.assertEqual(response.status_code, 201)

        ticket = Ticket.get_by_id(
            response.get_json()["ticket_id"]
        )

        self.assertEqual(
            ticket["user_id"],
            self.employee_id
        )

        self.assertEqual(ticket["status"], "Open")

        self.assertIsNone(ticket["technician_id"])


    def test_employee_cannot_impersonate_reporter(self):

        client = self.login_as(self.employee_id)

        response = client.post(
            "/api/workspace/tickets",
            json={
                "title": "Invalid Issue",
                "description": "Invalid reporter",
                "priority": "Medium",
                "user_id": self.other_employee_id
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_employee_cannot_assign_technician(self):

        client = self.login_as(self.employee_id)

        response = client.post(
            "/api/workspace/tickets",
            json={
                "title": "Invalid Assignment",
                "description": "Invalid technician",
                "priority": "Medium",
                "technician_id": self.technician_id
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_employee_cannot_select_other_asset(self):

        client = self.login_as(self.employee_id)

        response = client.post(
            "/api/workspace/tickets",
            json={
                "title": "Invalid Asset",
                "description": "Wrong asset",
                "priority": "Medium",
                "asset_id": self.other_asset_id
            }
        )

        self.assertEqual(response.status_code, 403)


    def test_employee_cannot_update_status(self):

        client = self.login_as(self.employee_id)

        response = client.patch(
            f"/api/workspace/tickets/{self.ticket_id}/status",
            json={"status": "Resolved"}
        )

        self.assertEqual(response.status_code, 403)


    # =========================
    # TECHNICIAN PERMISSIONS
    # =========================

    def test_technician_workspace(self):

        client = self.login_as(self.technician_id)

        response = client.get("/workspace")

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            b"Tickets Assigned to Me",
            response.data
        )


    def test_technician_only_assigned_tickets(self):

        client = self.login_as(self.technician_id)

        response = client.get(
            "/api/workspace/tickets"
        )

        self.assertEqual(response.status_code, 200)

        tickets = response.get_json()

        self.assertEqual(len(tickets), 1)

        self.assertEqual(
            tickets[0]["ticket_id"],
            self.ticket_id
        )


    def test_technician_status_workflow(self):

        client = self.login_as(self.technician_id)

        url = (
            f"/api/workspace/tickets/"
            f"{self.ticket_id}/status"
        )

        response = client.patch(
            url,
            json={"status": "In Progress"}
        )

        self.assertEqual(response.status_code, 200)

        response = client.patch(
            url,
            json={"status": "Resolved"}
        )

        self.assertEqual(response.status_code, 200)

        ticket = Ticket.get_by_id(self.ticket_id)

        self.assertEqual(
            ticket["status"],
            "Resolved"
        )


    def test_technician_cannot_skip_status(self):

        client = self.login_as(self.technician_id)

        response = client.patch(
            f"/api/workspace/tickets/{self.ticket_id}/status",
            json={"status": "Resolved"}
        )

        self.assertEqual(response.status_code, 400)


    def test_technician_cannot_modify_other_ticket(self):

        client = self.login_as(self.technician_id)

        response = client.patch(
            f"/api/workspace/tickets/{self.other_ticket_id}/status",
            json={"status": "In Progress"}
        )

        self.assertEqual(response.status_code, 403)


    def test_technician_cannot_change_ticket_fields(self):

        client = self.login_as(self.technician_id)

        response = client.patch(
            f"/api/workspace/tickets/{self.ticket_id}/status",
            json={
                "status": "In Progress",
                "priority": "Critical"
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_technician_cannot_delete_ticket(self):

        client = self.login_as(self.technician_id)

        response = client.delete(
            f"/tickets/{self.ticket_id}"
        )

        self.assertEqual(response.status_code, 403)


    def test_technician_cannot_manage_users(self):

        client = self.login_as(self.technician_id)

        response = client.get("/users")

        self.assertEqual(response.status_code, 403)


    # =========================
    # SECURITY TESTS
    # =========================

    def test_unauthenticated_workspace(self):

        client = app.test_client()

        response = client.get("/workspace")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.location.endswith("/login")
        )


    def test_unauthenticated_workspace_api(self):

        client = app.test_client()

        response = client.get(
            "/api/workspace/tickets"
        )

        self.assertEqual(response.status_code, 401)


    def test_workspace_requires_csrf(self):

        client = self.login_as(self.employee_id)

        client.environ_base.pop(
            "HTTP_X_CSRF_TOKEN",
            None
        )

        response = client.post(
            "/api/workspace/tickets",
            json={
                "title": "CSRF Test",
                "description": "Invalid request"
            }
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":

    unittest.main(verbosity=2)
