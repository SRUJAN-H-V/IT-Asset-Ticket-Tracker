
from database.database import get_db_connection


class User:

    # =========================
    # CREATE USER
    # =========================

    @staticmethod
    def create(name, email, department, role):

        connection = get_db_connection()

        try:

            query = """
                INSERT INTO users (
                    name,
                    email,
                    department,
                    role
                )
                VALUES (?, ?, ?, ?)
            """

            cursor = connection.execute(
                query,
                (
                    name,
                    email,
                    department,
                    role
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
    # GET ALL USERS
    # =========================

    @staticmethod
    def get_all():

        connection = get_db_connection()

        try:

            users = connection.execute(
                """
                SELECT * FROM users
                ORDER BY user_id DESC
                """
            ).fetchall()

            return users

        finally:

            connection.close()


    # =========================
    # GET USER BY ID
    # =========================

    @staticmethod
    def get_by_id(user_id):

        connection = get_db_connection()

        try:

            user = connection.execute(
                """
                SELECT * FROM users
                WHERE user_id = ?
                """,
                (user_id,)
            ).fetchone()

            return user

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

            query = """
                UPDATE users
                SET
                    name = ?,
                    email = ?,
                    department = ?,
                    role = ?
                WHERE user_id = ?
            """

            connection.execute(
                query,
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
