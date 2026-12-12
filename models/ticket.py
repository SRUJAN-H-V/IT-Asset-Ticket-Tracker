
from database.database import get_db_connection


class Ticket:

    # =========================
    # CREATE TICKET
    # =========================

    @staticmethod
    def create(
        title,
        description,
        priority,
        status,
        user_id,
        asset_id,
        technician_id
    ):

        connection = get_db_connection()

        try:

            query = """
                INSERT INTO tickets (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """

            cursor = connection.execute(
                query,
                (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id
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
    # GET ALL TICKETS + FILTERS
    # =========================

    @staticmethod
    def get_all(
        status=None,
        priority=None,
        user_id=None
    ):

        connection = get_db_connection()

        try:

            query = "SELECT * FROM tickets WHERE 1=1"

            parameters = []


            if status:

                query += " AND status = ?"

                parameters.append(status)


            if priority:

                query += " AND priority = ?"

                parameters.append(priority)


            if user_id:

                query += " AND user_id = ?"

                parameters.append(user_id)


            query += " ORDER BY ticket_id DESC"


            tickets = connection.execute(
                query,
                parameters
            ).fetchall()


            return tickets

        finally:

            connection.close()


    # =========================
    # GET TICKET BY ID
    # =========================

    @staticmethod
    def get_by_id(ticket_id):

        connection = get_db_connection()

        try:

            ticket = connection.execute(
                """
                SELECT * FROM tickets
                WHERE ticket_id = ?
                """,
                (ticket_id,)
            ).fetchone()

            return ticket

        finally:

            connection.close()


    # =========================
    # UPDATE TICKET
    # =========================

    @staticmethod
    def update(
        ticket_id,
        title,
        description,
        priority,
        status,
        user_id,
        asset_id,
        technician_id
    ):

        connection = get_db_connection()

        try:

            query = """
                UPDATE tickets
                SET
                    title = ?,
                    description = ?,
                    priority = ?,
                    status = ?,
                    user_id = ?,
                    asset_id = ?,
                    technician_id = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE ticket_id = ?
            """

            connection.execute(
                query,
                (
                    title,
                    description,
                    priority,
                    status,
                    user_id,
                    asset_id,
                    technician_id,
                    ticket_id
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # DELETE TICKET
    # =========================

    @staticmethod
    def delete(ticket_id):

        connection = get_db_connection()

        try:

            connection.execute(
                """
                DELETE FROM tickets
                WHERE ticket_id = ?
                """,
                (ticket_id,)
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()
