
from getpass import getpass

from database.database import (
    initialize_database,
    get_db_connection
)

from models.auth import Auth


def setup_password():

    initialize_database()

    email = input("Enter user email: ").strip()

    connection = get_db_connection()

    try:

        user = connection.execute(
            """
            SELECT user_id, name, role
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    finally:

        connection.close()


    if user is None:

        print("User not found.")

        return


    print(f"User: {user['name']}")

    print(f"Role: {user['role']}")


    password = getpass("Enter new password: ")

    if not 12 <= len(password) <= 128:

        print("Password must contain 12-128 characters.")

        return


    confirm = getpass("Confirm password: ")

    if password != confirm:

        print("Passwords do not match.")

        return


    Auth.set_password(
        user["user_id"],
        password
    )

    print("Password configured successfully.")


if __name__ == "__main__":

    setup_password()
