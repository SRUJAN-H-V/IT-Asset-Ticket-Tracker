
from database.database import get_db_connection


class Asset:

    # =========================
    # CREATE ASSET
    # =========================

    @staticmethod
    def create(
        asset_tag,
        asset_type,
        brand,
        model,
        serial_number,
        status,
        purchase_date,
        assigned_user_id
    ):

        connection = get_db_connection()

        try:

            query = """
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
            """

            cursor = connection.execute(
                query,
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

            connection.commit()

            return cursor.lastrowid

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # GET ALL ASSETS + FILTERS
    # =========================

    @staticmethod
    def get_all(status=None, asset_type=None, brand=None):

        connection = get_db_connection()

        try:

            query = "SELECT * FROM assets WHERE 1=1"

            parameters = []

            if status:

                query += " AND status = ?"

                parameters.append(status)

            if asset_type:

                query += " AND asset_type = ?"

                parameters.append(asset_type)

            if brand:

                query += " AND brand = ?"

                parameters.append(brand)

            query += " ORDER BY asset_id DESC"

            assets = connection.execute(
                query,
                parameters
            ).fetchall()

            return assets

        finally:

            connection.close()


    # =========================
    # GET ASSET BY ID
    # =========================

    @staticmethod
    def get_by_id(asset_id):

        connection = get_db_connection()

        try:

            asset = connection.execute(
                "SELECT * FROM assets WHERE asset_id = ?",
                (asset_id,)
            ).fetchone()

            return asset

        finally:

            connection.close()


    # =========================
    # UPDATE ASSET
    # =========================

    @staticmethod
    def update(
        asset_id,
        asset_tag,
        asset_type,
        brand,
        model,
        serial_number,
        status,
        purchase_date,
        assigned_user_id
    ):

        connection = get_db_connection()

        try:

            query = """
                UPDATE assets
                SET
                    asset_tag = ?,
                    asset_type = ?,
                    brand = ?,
                    model = ?,
                    serial_number = ?,
                    status = ?,
                    purchase_date = ?,
                    assigned_user_id = ?
                WHERE asset_id = ?
            """

            connection.execute(
                query,
                (
                    asset_tag,
                    asset_type,
                    brand,
                    model,
                    serial_number,
                    status,
                    purchase_date,
                    assigned_user_id,
                    asset_id
                )
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # =========================
    # DELETE ASSET
    # =========================

    @staticmethod
    def delete(asset_id):

        connection = get_db_connection()

        try:

            connection.execute(
                "DELETE FROM assets WHERE asset_id = ?",
                (asset_id,)
            )

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()
