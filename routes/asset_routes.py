
from flask import Blueprint, request, jsonify, render_template
from models.asset import Asset
from models.user import User
from datetime import date
import sqlite3


asset_routes = Blueprint("asset_routes", __name__)


VALID_STATUSES = [
    "Available",
    "Assigned",
    "Under Repair",
    "Retired"
]


# =========================
# VALIDATE ASSET DATA
# =========================

def validate_asset_data(data):

    if not isinstance(data, dict) or not data:
        return "A valid JSON request body is required"

    required_fields = [
        "asset_tag",
        "asset_type",
        "brand",
        "model",
        "serial_number"
    ]

    for field in required_fields:

        value = data.get(field)

        if not isinstance(value, str) or not value.strip():

            return f"{field.replace('_', ' ').capitalize()} is required"

        if len(value.strip()) > 150:

            return f"{field.replace('_', ' ').capitalize()} is too long"

    status = data.get("status")

    if status not in VALID_STATUSES:
        return "Invalid asset status"

    purchase_date = data.get("purchase_date")

    if purchase_date not in (None, ""):

        if not isinstance(purchase_date, str):
            return "Invalid purchase date"

        try:

            parsed_date = date.fromisoformat(purchase_date)

            if parsed_date.isoformat() != purchase_date:
                return "Purchase date must use YYYY-MM-DD"

            if parsed_date > date.today():
                return "Purchase date cannot be in the future"

        except ValueError:

            return "Invalid purchase date"

    assigned_user_id = data.get("assigned_user_id")

    if assigned_user_id is not None:

        if type(assigned_user_id) is not int or assigned_user_id <= 0:

            return "Assigned user ID must be a positive integer"

        if User.get_by_id(assigned_user_id) is None:

            return "Assigned user does not exist"

    if status == "Assigned" and assigned_user_id is None:

        return "Please select a user for the assigned asset"

    if status in ["Available", "Retired"] and assigned_user_id is not None:

        return "Available or retired assets cannot be assigned to a user"

    return None


# =========================
# DATABASE ERROR RESPONSE
# =========================

def asset_integrity_error(error):

    message = str(error).lower()

    if "unique constraint failed" in message:

        return jsonify({
            "error": "Asset tag or serial number already exists"
        }), 409

    if "foreign key constraint failed" in message:

        return jsonify({
            "error": "Assigned user does not exist"
        }), 400

    return jsonify({
        "error": "Asset data violates a database constraint"
    }), 400


# =========================
# ASSETS WEB PAGE
# =========================

@asset_routes.route("/assets-page", methods=["GET"])
def assets_page():

    return render_template("assets.html")


# =========================
# CREATE ASSET
# =========================

@asset_routes.route("/assets", methods=["POST"])
def create_asset():

    data = request.get_json(silent=True)

    if isinstance(data, dict):

        data.setdefault("status", "Available")

    error = validate_asset_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:

        asset_id = Asset.create(
            data["asset_tag"].strip(),
            data["asset_type"].strip(),
            data["brand"].strip(),
            data["model"].strip(),
            data["serial_number"].strip(),
            data["status"],
            data.get("purchase_date") or None,
            data.get("assigned_user_id")
        )

        return jsonify({
            "message": "Asset created successfully",
            "asset_id": asset_id
        }), 201

    except sqlite3.IntegrityError as error:

        return asset_integrity_error(error)


# =========================
# GET ALL ASSETS + FILTERS
# =========================

@asset_routes.route("/assets", methods=["GET"])
def get_assets():

    status = request.args.get("status")
    asset_type = request.args.get("asset_type")
    brand = request.args.get("brand")

    if status and status not in VALID_STATUSES:

        return jsonify({
            "error": "Invalid asset status"
        }), 400

    assets = Asset.get_all(
        status=status,
        asset_type=asset_type,
        brand=brand
    )

    return jsonify([
        dict(asset) for asset in assets
    ]), 200


# =========================
# GET ONE ASSET
# =========================

@asset_routes.route("/assets/<int:asset_id>", methods=["GET"])
def get_asset(asset_id):

    asset = Asset.get_by_id(asset_id)

    if asset is None:

        return jsonify({
            "error": "Asset not found"
        }), 404

    return jsonify(dict(asset)), 200


# =========================
# UPDATE ASSET
# =========================

@asset_routes.route("/assets/<int:asset_id>", methods=["PUT"])
def update_asset(asset_id):

    asset = Asset.get_by_id(asset_id)

    if asset is None:

        return jsonify({
            "error": "Asset not found"
        }), 404

    data = request.get_json(silent=True)

    error = validate_asset_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:

        Asset.update(
            asset_id,
            data["asset_tag"].strip(),
            data["asset_type"].strip(),
            data["brand"].strip(),
            data["model"].strip(),
            data["serial_number"].strip(),
            data["status"],
            data.get("purchase_date") or None,
            data.get("assigned_user_id")
        )

        return jsonify({
            "message": "Asset updated successfully"
        }), 200

    except sqlite3.IntegrityError as error:

        return asset_integrity_error(error)


# =========================
# DELETE ASSET
# =========================

@asset_routes.route("/assets/<int:asset_id>", methods=["DELETE"])
def delete_asset(asset_id):

    asset = Asset.get_by_id(asset_id)

    if asset is None:

        return jsonify({
            "error": "Asset not found"
        }), 404

    Asset.delete(asset_id)

    return jsonify({
        "message": "Asset deleted successfully"
    }), 200
