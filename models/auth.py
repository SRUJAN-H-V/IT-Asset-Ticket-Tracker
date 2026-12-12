
from database.database import get_db_connection

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


class Auth:

    @staticmethod
    def get_account_by_email(email):

        connection = get_db_connection()

        try:

            return connection.execute(
                """
                SELECT
                    users.user_id,
                    users.name,
                    users.email,
                    users.role,
                    user_credentials.password_hash,
                    user_credentials.session_version
                FROM users
                JOIN user_credentials
                    ON users.user_id =
                       user_credentials.user_id
                WHERE users.email = ?
                """,
                (email,)
            ).fetchone()

        finally:

            connection.close()


    @staticmethod
    def authenticate(email, password):

        account = Auth.get_account_by_email(email)

        if account is None:

            return None

        if not check_password_hash(
            account["password_hash"],
            password
        ):

            return None

        return {
            "user_id": account["user_id"],
            "session_version": account["session_version"]
        }


    @staticmethod
    def set_password(user_id, password):

        password_hash = generate_password_hash(password)

        connection = get_db_connection()

        try:

            connection.execute(
                """
                INSERT INTO user_credentials (
                    user_id,
                    password_hash
                )
                VALUES (?, ?)

                ON CONFLICT(user_id)
                DO UPDATE SET
                    password_hash = excluded.password_hash,
                    session_version = session_version + 1,
                    password_updated_at = CURRENT_TIMESTAMP
                """,
                (
                    user_id,
                    password_hash
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    @staticmethod
    def get_session_user(user_id, session_version):

        connection = get_db_connection()

        try:

            return connection.execute(
                """
                SELECT
                    users.user_id,
                    users.name,
                    users.email,
                    users.department,
                    users.role
                FROM users
                JOIN user_credentials
                    ON users.user_id =
                       user_credentials.user_id
                WHERE users.user_id = ?
                  AND user_credentials.session_version = ?
                """,
                (
                    user_id,
                    session_version
                )
            ).fetchone()

        finally:

            connection.close()
