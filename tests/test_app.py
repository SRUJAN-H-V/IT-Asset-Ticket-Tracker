
import unittest
import tempfile
import sqlite3

from pathlib import Path
from unittest.mock import patch

from app import app

from database.database import initialize_database

from models.user import User
from models.auth import Auth
from models.ticket import Ticket


class AppTests(unittest.TestCase):

    # =========================
    # TEST DATABASE SETUP
    # =========================

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        self.db_patch = patch(
            "database.database.DATABASE_PATH",
            self.db_path
        )

        self.db_patch.start()

        self.addCleanup(self.db_patch.stop)

        initialize_database()

        self.client = app.test_client()

        # Create an authenticated test administrator
        self.admin_id = User.create(
            "Test Administrator",
            "admin@example.com",
            "Administration",
            "Admin"
        )

        Auth.set_password(
            self.admin_id,
            "AutomatedTestPassword123!"
        )

        # Configure authenticated session
        with self.client.session_transaction() as session:

            session["user_id"] = self.admin_id
            session["session_version"] = 1
            session["csrf_token"] = "automated-test-csrf"
            session.permanent = True

        # Automatically include CSRF token
        self.client.environ_base[
            "HTTP_X_CSRF_TOKEN"
        ] = "automated-test-csrf"


    # =========================
    # HELPER FUNCTIONS
    # =========================

    def create_user(
        self,
        name="Test Employee",
        email="employee@example.com",
        role="Employee"
    ):

        response = self.client.post(
            "/users",
            json={
                "name": name,
                "email": email,
                "department": "IT",
                "role": role
            }
        )

        self.assertEqual(
            response.status_code,
            201,
            response.get_json()
        )

        return response.get_json()["user_id"]


    def asset_data(self, **changes):

        data = {
            "asset_tag": "TEST-001",
            "asset_type": "Laptop",
            "brand": "Dell",
            "model": "Latitude",
            "serial_number": "TEST-SN-001",
            "purchase_date": "2025-01-01",
            "status": "Available",
            "assigned_user_id": None
        }

        data.update(changes)

        return data


    def create_asset(self, **changes):

        response = self.client.post(
            "/assets",
            json=self.asset_data(**changes)
        )

        self.assertEqual(
            response.status_code,
            201,
            response.get_json()
        )

        return response.get_json()["asset_id"]


    def ticket_data(self, user_id, **changes):

        data = {
            "title": "Laptop Wi-Fi Issue",
            "description": "Unable to connect to Wi-Fi",
            "priority": "High",
            "status": "Open",
            "user_id": user_id,
            "asset_id": None,
            "technician_id": None
        }

        data.update(changes)

        return data


    def create_ticket(self, user_id, **changes):

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(
                user_id,
                **changes
            )
        )

        self.assertEqual(
            response.status_code,
            201,
            response.get_json()
        )

        return response.get_json()["ticket_id"]


    # =========================
    # WEBPAGE TESTS
    # =========================

    def test_home_page(self):

        response = self.client.get("/")

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.headers["Location"].endswith(
                "/dashboard"
            )
        )

        response = self.client.get(
            "/",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.request.path,
            "/dashboard"
        )


    def test_all_webpages(self):

        pages = [
            "/dashboard",
            "/users-page",
            "/assets-page",
            "/tickets-page"
        ]

        for page in pages:

            with self.subTest(page=page):

                response = self.client.get(page)

                self.assertEqual(
                    response.status_code,
                    200
                )


    # =========================
    # USER MANAGEMENT TESTS
    # =========================

    def test_create_user(self):

        user_id = self.create_user()

        response = self.client.get(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["name"],
            "Test Employee"
        )


    def test_list_users(self):

        employee_id = self.create_user()

        response = self.client.get("/users")

        self.assertEqual(response.status_code, 200)

        users = response.get_json()

        # One administrator from setUp()
        # One employee from create_user()
        self.assertEqual(len(users), 2)

        user_ids = {
            user["user_id"] for user in users
        }

        self.assertIn(self.admin_id, user_ids)

        self.assertIn(employee_id, user_ids)


    def test_update_user(self):

        user_id = self.create_user()

        response = self.client.put(
            f"/users/{user_id}",
            json={
                "name": "Updated Employee",
                "email": "employee@example.com",
                "department": "Support",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 200)

        user = self.client.get(
            f"/users/{user_id}"
        ).get_json()

        self.assertEqual(
            user["name"],
            "Updated Employee"
        )


    def test_delete_user(self):

        user_id = self.create_user()

        response = self.client.delete(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 404)


    def test_duplicate_email(self):

        self.create_user()

        response = self.client.post(
            "/users",
            json={
                "name": "Another Employee",
                "email": "employee@example.com",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 409)


    def test_invalid_email(self):

        response = self.client.post(
            "/users",
            json={
                "name": "Invalid User",
                "email": "invalid-email",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_whitespace_user(self):

        response = self.client.post(
            "/users",
            json={
                "name": "   ",
                "email": "test@example.com",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_user_role(self):

        response = self.client.post(
            "/users",
            json={
                "name": "Invalid Role",
                "email": "role@example.com",
                "department": "IT",
                "role": "Unknown"
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_json(self):

        endpoints = [
            "/users",
            "/assets",
            "/tickets"
        ]

        for endpoint in endpoints:

            with self.subTest(endpoint=endpoint):

                response = self.client.post(
                    endpoint,
                    data="{invalid json",
                    content_type="application/json"
                )

                self.assertEqual(
                    response.status_code,
                    400
                )


    # =========================
    # ASSET MANAGEMENT TESTS
    # =========================

    def test_create_asset(self):

        asset_id = self.create_asset()

        response = self.client.get(
            f"/assets/{asset_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["asset_tag"],
            "TEST-001"
        )


    def test_update_asset(self):

        asset_id = self.create_asset()

        response = self.client.put(
            f"/assets/{asset_id}",
            json=self.asset_data(
                brand="HP",
                model="EliteBook"
            )
        )

        self.assertEqual(response.status_code, 200)

        asset = self.client.get(
            f"/assets/{asset_id}"
        ).get_json()

        self.assertEqual(asset["brand"], "HP")


    def test_delete_asset(self):

        asset_id = self.create_asset()

        response = self.client.delete(
            f"/assets/{asset_id}"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/assets/{asset_id}"
        )

        self.assertEqual(response.status_code, 404)


    def test_duplicate_asset_tag(self):

        self.create_asset()

        response = self.client.post(
            "/assets",
            json=self.asset_data(
                serial_number="ANOTHER-SERIAL"
            )
        )

        self.assertEqual(response.status_code, 409)


    def test_duplicate_serial_number(self):

        self.create_asset()

        response = self.client.post(
            "/assets",
            json=self.asset_data(
                asset_tag="TEST-002"
            )
        )

        self.assertEqual(response.status_code, 409)


    def test_asset_assignment(self):

        user_id = self.create_user()

        asset_id = self.create_asset(
            status="Assigned",
            assigned_user_id=user_id
        )

        asset = self.client.get(
            f"/assets/{asset_id}"
        ).get_json()

        self.assertEqual(
            asset["assigned_user_id"],
            user_id
        )

        self.assertEqual(
            asset["status"],
            "Assigned"
        )


    def test_invalid_asset_assignment(self):

        response = self.client.post(
            "/assets",
            json=self.asset_data(
                status="Assigned"
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_nonexistent_assigned_user(self):

        response = self.client.post(
            "/assets",
            json=self.asset_data(
                status="Assigned",
                assigned_user_id=999999
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_purchase_date(self):

        response = self.client.post(
            "/assets",
            json=self.asset_data(
                purchase_date="2025-02-30"
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_asset_filters(self):

        self.create_asset()

        self.create_asset(
            asset_tag="TEST-002",
            serial_number="TEST-SN-002",
            asset_type="Monitor",
            brand="Samsung",
            status="Under Repair"
        )

        response = self.client.get(
            "/assets?status=Available"
            "&asset_type=Laptop&brand=Dell"
        )

        self.assertEqual(response.status_code, 200)

        assets = response.get_json()

        self.assertEqual(len(assets), 1)

        self.assertEqual(
            assets[0]["asset_tag"],
            "TEST-001"
        )


    # =========================
    # TICKET MANAGEMENT TESTS
    # =========================

    def test_create_ticket(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        response = self.client.get(
            f"/tickets/{ticket_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["status"],
            "Open"
        )


    def test_optional_ticket_relationships(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        ticket = self.client.get(
            f"/tickets/{ticket_id}"
        ).get_json()

        self.assertIsNone(ticket["asset_id"])

        self.assertIsNone(ticket["technician_id"])


    def test_update_ticket(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        response = self.client.put(
            f"/tickets/{ticket_id}",
            json=self.ticket_data(
                user_id,
                priority="Critical",
                status="Resolved"
            )
        )

        self.assertEqual(response.status_code, 200)

        ticket = self.client.get(
            f"/tickets/{ticket_id}"
        ).get_json()

        self.assertEqual(
            ticket["priority"],
            "Critical"
        )

        self.assertEqual(
            ticket["status"],
            "Resolved"
        )


    def test_delete_ticket(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        response = self.client.delete(
            f"/tickets/{ticket_id}"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/tickets/{ticket_id}"
        )

        self.assertEqual(response.status_code, 404)


    def test_invalid_ticket_user(self):

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(999999)
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_ticket_asset(self):

        user_id = self.create_user()

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(
                user_id,
                asset_id=999999
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_ticket_priority(self):

        user_id = self.create_user()

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(
                user_id,
                priority="Invalid"
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_invalid_technician_role(self):

        user_id = self.create_user()

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(
                user_id,
                technician_id=user_id,
                status="Assigned"
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_missing_technician(self):

        user_id = self.create_user()

        response = self.client.post(
            "/tickets",
            json=self.ticket_data(
                user_id,
                status="In Progress"
            )
        )

        self.assertEqual(response.status_code, 400)


    def test_ticket_filters(self):

        user_id = self.create_user()

        self.create_ticket(user_id)

        self.create_ticket(
            user_id,
            priority="Low",
            status="Closed"
        )

        response = self.client.get(
            "/tickets?status=Open&priority=High"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.get_json()),
            1
        )


    # =========================
    # DATABASE LOCKING TESTS
    # =========================

    def test_user_locking_regression(self):

        user_id = self.create_user()

        duplicate = self.client.post(
            "/users",
            json={
                "name": "Duplicate User",
                "email": "employee@example.com",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(
            duplicate.status_code,
            409
        )

        response = self.client.delete(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.create_user()


    def test_asset_locking_regression(self):

        asset_id = self.create_asset()

        duplicate = self.client.post(
            "/assets",
            json=self.asset_data()
        )

        self.assertEqual(
            duplicate.status_code,
            409
        )

        response = self.client.delete(
            f"/assets/{asset_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.create_asset()


    def test_ticket_transaction_rollback(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        with self.assertRaises(
            sqlite3.IntegrityError
        ):

            Ticket.create(
                "Invalid Ticket",
                "Invalid foreign key",
                "High",
                "Open",
                999999,
                None,
                None
            )

        response = self.client.delete(
            f"/tickets/{ticket_id}"
        )

        self.assertEqual(response.status_code, 200)

        self.create_ticket(user_id)


    # =========================
    # RELATIONSHIP TESTS
    # =========================

    def test_release_asset_after_user_deletion(self):

        user_id = self.create_user()

        asset_id = self.create_asset(
            status="Assigned",
            assigned_user_id=user_id
        )

        response = self.client.delete(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 200)

        asset = self.client.get(
            f"/assets/{asset_id}"
        ).get_json()

        self.assertIsNone(
            asset["assigned_user_id"]
        )

        self.assertEqual(
            asset["status"],
            "Available"
        )


    def test_technician_role_change(self):

        user_id = self.create_user()

        technician_id = self.create_user(
            name="Test Technician",
            email="tech@example.com",
            role="Technician"
        )

        self.create_ticket(
            user_id,
            status="Assigned",
            technician_id=technician_id
        )

        response = self.client.put(
            f"/users/{technician_id}",
            json={
                "name": "Test Technician",
                "email": "tech@example.com",
                "department": "IT",
                "role": "Employee"
            }
        )

        self.assertEqual(response.status_code, 400)


    def test_reopen_ticket_after_technician_deletion(self):

        user_id = self.create_user()

        technician_id = self.create_user(
            name="Test Technician",
            email="tech@example.com",
            role="Technician"
        )

        ticket_id = self.create_ticket(
            user_id,
            status="In Progress",
            technician_id=technician_id
        )

        response = self.client.delete(
            f"/users/{technician_id}"
        )

        self.assertEqual(response.status_code, 200)

        ticket = self.client.get(
            f"/tickets/{ticket_id}"
        ).get_json()

        self.assertIsNone(
            ticket["technician_id"]
        )

        self.assertEqual(
            ticket["status"],
            "Open"
        )


    def test_reporter_deletion_cascade(self):

        user_id = self.create_user()

        ticket_id = self.create_ticket(user_id)

        response = self.client.delete(
            f"/users/{user_id}"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            f"/tickets/{ticket_id}"
        )

        self.assertEqual(response.status_code, 404)


    # =========================
    # DASHBOARD TESTS
    # =========================

    def test_empty_dashboard(self):

        response = self.client.get(
            "/api/dashboard"
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertEqual(
            data["assets"]["total"],
            0
        )

        self.assertEqual(
            data["tickets"]["total"],
            0
        )


    def test_dashboard_statistics(self):

        user_id = self.create_user()

        self.create_asset()

        self.create_asset(
            asset_tag="TEST-002",
            serial_number="TEST-SN-002",
            status="Assigned",
            assigned_user_id=user_id
        )

        self.create_ticket(user_id)

        self.create_ticket(
            user_id,
            status="Resolved",
            priority="Critical"
        )

        response = self.client.get(
            "/api/dashboard"
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertEqual(
            data["assets"]["total"],
            2
        )

        self.assertEqual(
            data["assets"]["available"],
            1
        )

        self.assertEqual(
            data["assets"]["assigned"],
            1
        )

        self.assertEqual(
            data["assets"]["by_type"]["Laptop"],
            2
        )

        self.assertEqual(
            data["tickets"]["total"],
            2
        )

        self.assertEqual(
            data["tickets"]["open"],
            1
        )

        self.assertEqual(
            data["tickets"]["resolved"],
            1
        )

        self.assertEqual(
            data["tickets"]["high_priority"],
            2
        )

        self.assertEqual(
            data["tickets"]["by_department"]["IT"],
            2
        )


# =========================
# RUN TESTS DIRECTLY
# =========================

if __name__ == "__main__":

    unittest.main(verbosity=2)
