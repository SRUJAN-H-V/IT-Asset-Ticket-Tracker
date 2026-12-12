
import time

from database.database import get_db_connection


class LoginLimiter:

    ACCOUNT_LIMIT = 5

    IP_LIMIT = 30

    WINDOW_SECONDS = 15 * 60


    @staticmethod
    def allow_attempt(email, ip_address):

        connection = get_db_connection()

        current_time = int(time.time())

        cutoff = (
            current_time -
            LoginLimiter.WINDOW_SECONDS
        )

        email = email.strip().lower()

        try:

            connection.execute("BEGIN IMMEDIATE")


            # Remove expired attempts
            connection.execute(
                """
                DELETE FROM login_attempts
                WHERE attempted_at <= ?
                """,
                (cutoff,)
            )


            account_attempts = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM login_attempts
                WHERE email = ?
                  AND ip_address = ?
                """,
                (email, ip_address)
            ).fetchone()["count"]


            ip_attempts = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM login_attempts
                WHERE ip_address = ?
                """,
                (ip_address,)
            ).fetchone()["count"]


            if (
                account_attempts >=
                LoginLimiter.ACCOUNT_LIMIT

                or

                ip_attempts >=
                LoginLimiter.IP_LIMIT
            ):

                connection.commit()

                return False


            # Reserve an attempt before password verification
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
                    email,
                    ip_address,
                    current_time
                )
            )

            connection.commit()

            return True

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    @staticmethod
    def clear_account_attempts(email, ip_address):

        connection = get_db_connection()

        try:

            connection.execute(
                """
                DELETE FROM login_attempts
                WHERE email = ?
                  AND ip_address = ?
                """,
                (
                    email.strip().lower(),
                    ip_address
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()
