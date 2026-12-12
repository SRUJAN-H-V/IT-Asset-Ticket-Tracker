
from database.database import get_db_connection


class User:

    # =========================
    # ADMIN ACCOUNT PROTECTION
    # =========================

    @staticmethod
    def protect_last_admin(connection, user_id):

        account = connection.execute(
            """
            SELECT users.user_id
            FROM users
            JOIN user_credentials
                ON users.user_id =
                   user_credentials.user_id
            WHERE users.user_id = ?
              AND users.role = 'Admin'
            """,
            (user_id,)
        ).fetchone()

        if account is None:
            return

        count = connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM users
            JOIN user_credentials
                ON users.user_id =
                   user_credentials.user_id
            WHERE users.role = 'Admin'
            """
        ).fetchone()["count"]

        if count <= 1:

            raise ValueError(
                "Cannot remove the last administrator "
                "account with configured login credentials."
            )


    # =========================
    # CREATE USER
    # =========================

    @staticmethod
    def create(name, email, department, role):

        connection = get_db_connection()

        try:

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

            connection.commit()

            return cursor.lastrowid

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # GET ALL USERS
    # =========================

    @staticmethod
    def get_all():

        connection = get_db_connection()

        try:

            return connection.execute(
                """
                SELECT *
                FROM users
                ORDER BY user_id DESC
                """
            ).fetchall()

        finally:

            connection.close()


    # =========================
    # GET USER BY ID
    # =========================

    @staticmethod
    def get_by_id(user_id):

        connection = get_db_connection()

        try:

            return connection.execute(
                """
                SELECT *
                FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            ).fetchone()

        finally:

            connection.close()


    # =========================
    # UPDATE USER
    # =========================

    @staticmethod
    def update(
        user_id,
        name,
        email,
        department,
        role
    ):

        connection = get_db_connection()

        try:

            connection.execute("BEGIN IMMEDIATE")

            existing_user = connection.execute(
                """
                SELECT role
                FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            ).fetchone()


            # Protect the last usable administrator
            if (
                existing_user is not None
                and existing_user["role"] == "Admin"
                and role != "Admin"
            ):

                User.protect_last_admin(
                    connection,
                    user_id
                )


            # Protect technician relationships
            if (
                existing_user is not None
                and existing_user["role"] == "Technician"
                and role != "Technician"
            ):

                assigned_tickets = connection.execute(
                    """
                    SELECT COUNT(*) AS count
                    FROM tickets
                    WHERE technician_id = ?
                    """,
                    (user_id,)
                ).fetchone()["count"]

                if assigned_tickets > 0:

                    raise ValueError(
                        "Cannot change technician role while "
                        "tickets reference this technician. "
                        "Reassign or remove those references first."
                    )


            connection.execute(
                """
                UPDATE users
                SET
                    name = ?,
                    email = ?,
                    department = ?,
                    role = ?
                WHERE user_id = ?
                """,
                (
                    name,
                    email,
                    department,
                    role,
                    user_id
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # DELETE USER
    # =========================

    @staticmethod
    def delete(user_id):

        connection = get_db_connection()

        try:

            connection.execute("BEGIN IMMEDIATE")


            # Protect administrator access
            User.protect_last_admin(
                connection,
                user_id
            )


            # Release assigned assets
            connection.execute(
                """
                UPDATE assets
                SET
                    status = CASE
                        WHEN status = 'Assigned'
                        THEN 'Available'
                        ELSE status
                    END,
                    assigned_user_id = NULL
                WHERE assigned_user_id = ?
                """,
                (user_id,)
            )


            # Reopen tickets assigned to this technician
            connection.execute(
                """
                UPDATE tickets
                SET
                    status = CASE
                        WHEN status IN (
                            'Assigned',
                            'In Progress'
                        )
                        THEN 'Open'
                        ELSE status
                    END,
                    technician_id = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE technician_id = ?
                """,
                (user_id,)
            )


            # Delete user and associated credentials
            connection.execute(
                """
                DELETE FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()
