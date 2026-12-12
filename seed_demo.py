
from datetime import date, timedelta
import random

from database.database import (
    initialize_database,
    get_db_connection
)


# Reproducible demonstration data
rng = random.Random(42)


EMPLOYEES = [
    ("Arjun Kumar", "Finance"),
    ("Priya Sharma", "HR"),
    ("Rahul Reddy", "Engineering"),
    ("Sneha Rao", "Marketing"),
    ("Kiran Patel", "Operations"),
    ("Ananya Singh", "Finance"),
    ("Vikram Shetty", "Engineering"),
    ("Meera Nair", "HR"),
    ("Aditya Gupta", "Sales"),
    ("Divya Joshi", "Operations")
]

TECHNICIANS = [
    ("Rohan Verma", "IT Support"),
    ("Nikhil Rao", "IT Support"),
    ("Kavya Reddy", "IT Support"),
    ("Akash Kumar", "IT Support")
]

ADMINS = [
    ("Amit Sharma", "Administration"),
    ("Neha Patel", "Administration")
]


ASSET_CATALOG = [
    ("Laptop", "Dell", "Latitude 5440"),
    ("Laptop", "HP", "EliteBook 840"),
    ("Laptop", "Lenovo", "ThinkPad E14"),
    ("Desktop", "Dell", "OptiPlex 7010"),
    ("Desktop", "HP", "ProDesk 400"),
    ("Monitor", "Samsung", "S24 Series"),
    ("Monitor", "LG", "UltraGear"),
    ("Printer", "HP", "LaserJet Pro"),
    ("Router", "TP-Link", "Archer AX23"),
    ("Keyboard", "Logitech", "K120"),
    ("Mouse", "Logitech", "M185"),
    ("UPS", "APC", "Back-UPS 600")
]


TICKET_ISSUES = [
    ("Wi-Fi connection failure",
     "Unable to connect to the office wireless network."),

    ("Laptop overheating",
     "Laptop becomes excessively hot during normal usage."),

    ("Printer not responding",
     "Unable to print documents from the workstation."),

    ("Software installation request",
     "Required business software needs to be installed."),

    ("Slow system performance",
     "Applications take longer than expected to load."),

    ("Monitor display issue",
     "Monitor flickers intermittently during operation."),

    ("Keyboard malfunction",
     "Several keyboard keys are not responding."),

    ("Email synchronization issue",
     "New emails are not appearing in the email client."),

    ("Operating system update",
     "Workstation requires pending system updates."),

    ("Network connectivity issue",
     "Intermittent network disconnection during work."),

    ("Storage space warning",
     "Available storage space is critically low."),

    ("Application crashing",
     "Business application closes unexpectedly."),

    ("Battery charging issue",
     "Laptop battery is not charging correctly."),

    ("Mouse not working",
     "Mouse movement and clicks are unresponsive."),

    ("System startup failure",
     "Computer fails to start normally.")
]


# =========================
# SEED DEMONSTRATION DATA
# =========================

def seed_demo():

    initialize_database()

    connection = get_db_connection()

    created_users = 0
    created_assets = 0
    created_tickets = 0

    try:

        connection.execute("BEGIN IMMEDIATE")

        employee_ids = []
        technician_ids = []
        asset_ids = []


        # =========================
        # CREATE DEMO USERS
        # =========================

        groups = [
            ("Employee", EMPLOYEES),
            ("Technician", TECHNICIANS),
            ("Admin", ADMINS)
        ]

        for role, people in groups:

            for index, (name, department) in enumerate(
                people, start=1
            ):

                email = (
                    f"demo.{role.lower()}"
                    f"{index}@example.com"
                )

                existing = connection.execute(
                    """
                    SELECT user_id, role
                    FROM users
                    WHERE email = ?
                    """,
                    (email,)
                ).fetchone()

                if existing:

                    user_id = existing["user_id"]

                    if existing["role"] != role:

                        raise ValueError(
                            f"Demo user role conflict: {email}"
                        )

                else:

                    cursor = connection.execute(
                        """
                        INSERT INTO users (
                            name,
                            email,
                            department,
                            role
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (name, email, department, role)
                    )

                    user_id = cursor.lastrowid

                    created_users += 1

                if role == "Employee":

                    employee_ids.append(user_id)

                elif role == "Technician":

                    technician_ids.append(user_id)


        # =========================
        # CREATE DEMO ASSETS
        # =========================

        asset_statuses = (
            ["Assigned"] * 16 +
            ["Available"] * 8 +
            ["Under Repair"] * 4 +
            ["Retired"] * 2
        )

        rng.shuffle(asset_statuses)

        for index in range(1, 31):

            asset_tag = f"DEMO-ASSET-{index:03d}"

            serial_number = f"DEMO-SN-{index:05d}"

            asset_type, brand, model = rng.choice(
                ASSET_CATALOG
            )

            status = asset_statuses[index - 1]

            assigned_user_id = None

            if status == "Assigned":

                assigned_user_id = rng.choice(
                    employee_ids
                )

            purchase_date = (
                date.today() -
                timedelta(days=rng.randint(90, 1200))
            ).isoformat()

            existing = connection.execute(
                """
                SELECT asset_id
                FROM assets
                WHERE asset_tag = ?
                  AND serial_number = ?
                """,
                (asset_tag, serial_number)
            ).fetchone()

            if existing:

                asset_id = existing["asset_id"]

            else:

                cursor = connection.execute(
                    """
                    INSERT INTO assets (
                        asset_tag,
                        asset_type,
                        brand,
                        model,
                        serial_number,
                        status,
                        purchase_date,
                        assigned_user_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        asset_tag,
                        asset_type,
                        brand,
                        model,
                        serial_number,
                        status,
                        purchase_date,
                        assigned_user_id
                    )
                )

                asset_id = cursor.lastrowid

                created_assets += 1

            asset_ids.append(asset_id)


        # =========================
        # CREATE DEMO TICKETS
        # =========================

        ticket_statuses = (
            ["Open"] * 10 +
            ["Assigned"] * 8 +
            ["In Progress"] * 7 +
            ["Resolved"] * 10 +
            ["Closed"] * 5
        )

        rng.shuffle(ticket_statuses)

        priorities = (
            ["Low"] * 8 +
            ["Medium"] * 16 +
            ["High"] * 12 +
            ["Critical"] * 4
        )

        rng.shuffle(priorities)

        for index in range(1, 41):

            issue, description = TICKET_ISSUES[
                (index - 1) % len(TICKET_ISSUES)
            ]

            prefix = f"[DEMO-{index:03d}] "

            title = prefix + issue

            status = ticket_statuses[index - 1]

            priority = priorities[index - 1]

            user_id = rng.choice(employee_ids)

            asset_id = rng.choice(asset_ids)

            technician_id = None

            if status != "Open":

                technician_id = rng.choice(
                    technician_ids
                )

            existing = connection.execute(
                """
                SELECT ticket_id
                FROM tickets
                WHERE title LIKE ?
                """,
                (prefix + "%",)
            ).fetchone()

            if existing:

                continue

            created_date = (
                date.today() -
                timedelta(days=rng.randint(0, 60))
            ).isoformat()

            connection.execute(
                """
                INSERT INTO tickets (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id,
                    created_date + " 09:00:00",
                    date.today().isoformat() + " 09:00:00"
                )
            )

            created_tickets += 1


        connection.commit()


        # =========================
        # DISPLAY RESULTS
        # =========================

        print("\n" + "=" * 48)

        print("DEMONSTRATION DATA INITIALIZED")

        print("=" * 48)

        print(f"New users created   : {created_users}")

        print(f"New assets created  : {created_assets}")

        print(f"New tickets created : {created_tickets}")

        print("-" * 48)

        print(
            "Total new records   :",
            created_users +
            created_assets +
            created_tickets
        )

        print("=" * 48)

        print("Existing records preserved.")

        print("Demo data initialization successful.\n")


    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


if __name__ == "__main__":

    seed_demo()
