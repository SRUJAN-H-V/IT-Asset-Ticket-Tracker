
from database.database import get_db_connection


class Workspace:

    # =========================
    # GET PERSONAL ASSETS
    # =========================

    @staticmethod
    def get_assets(user_id):

        connection = get_db_connection()

        try:

            return connection.execute(
                """
                SELECT *
                FROM assets
                WHERE assigned_user_id = ?
                ORDER BY asset_id DESC
                """,
                (user_id,)
            ).fetchall()

        finally:

            connection.close()


    # =========================
    # GET PERSONAL TICKETS
    # =========================

    @staticmethod
    def get_tickets(user_id, role):

        connection = get_db_connection()

        try:

            query = """
                SELECT
                    tickets.*,
                    reporter.name AS reporter_name,
                    technician.name AS technician_name,
                    assets.asset_tag AS asset_tag
                FROM tickets

                JOIN users AS reporter
                    ON tickets.user_id = reporter.user_id

                LEFT JOIN users AS technician
                    ON tickets.technician_id =
                       technician.user_id

                LEFT JOIN assets
                    ON tickets.asset_id = assets.asset_id
            """

            if role == "Technician":

                query += """
                    WHERE tickets.user_id = ?
                       OR tickets.technician_id = ?
                """

                parameters = (user_id, user_id)

            else:

                query += """
                    WHERE tickets.user_id = ?
                """

                parameters = (user_id,)

            query += " ORDER BY tickets.ticket_id DESC"

            return connection.execute(
                query,
                parameters
            ).fetchall()

        finally:

            connection.close()


    # =========================
    # CREATE PERSONAL TICKET
    # =========================

    @staticmethod
    def create_ticket(
        user_id,
        title,
        description,
        priority,
        asset_id=None
    ):

        connection = get_db_connection()

        try:

            connection.execute("BEGIN IMMEDIATE")

            # Verify the current role inside the transaction
            user = connection.execute(
                """
                SELECT role
                FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            ).fetchone()

            if (
                user is None
                or user["role"] not in (
                    "Employee",
                    "Technician"
                )
            ):

                raise PermissionError(
                    "Access denied"
                )


            # A user can only select their own asset
            if asset_id is not None:

                asset = connection.execute(
                    """
                    SELECT asset_id
                    FROM assets
                    WHERE asset_id = ?
                      AND assigned_user_id = ?
                    """,
                    (asset_id, user_id)
                ).fetchone()

                if asset is None:

                    raise PermissionError(
                        "You can only select your own assets"
                    )


            cursor = connection.execute(
                """
                INSERT INTO tickets (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id
                )
                VALUES (?, ?, ?, 'Open', ?, ?, NULL)
                """,
                (
                    title,
                    description,
                    priority,
                    user_id,
                    asset_id
                )
            )

            connection.commit()

            return cursor.lastrowid

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # TECHNICIAN STATUS UPDATE
    # =========================

    @staticmethod
    def update_ticket_status(
        ticket_id,
        technician_id,
        new_status
    ):

        connection = get_db_connection()

        try:

            connection.execute("BEGIN IMMEDIATE")

            technician = connection.execute(
                """
                SELECT user_id
                FROM users
                WHERE user_id = ?
                  AND role = 'Technician'
                """,
                (technician_id,)
            ).fetchone()

            if technician is None:

                raise PermissionError(
                    "Technician access required"
                )


            ticket = connection.execute(
                """
                SELECT ticket_id, status
                FROM tickets
                WHERE ticket_id = ?
                  AND technician_id = ?
                """,
                (ticket_id, technician_id)
            ).fetchone()

            if ticket is None:

                raise PermissionError(
                    "This ticket is not assigned to you"
                )


            allowed_transitions = {
                "Assigned": ["In Progress"],
                "In Progress": ["Resolved"]
            }

            allowed_statuses = allowed_transitions.get(
                ticket["status"],
                []
            )

            if new_status not in allowed_statuses:

                raise ValueError(
                    "Invalid ticket status transition"
                )


            connection.execute(
                """
                UPDATE tickets
                SET status = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE ticket_id = ?
                  AND technician_id = ?
                """,
                (
                    new_status,
                    ticket_id,
                    technician_id
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()
