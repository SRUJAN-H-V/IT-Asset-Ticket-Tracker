
from flask import Blueprint, request, jsonify, render_template
from models.user import User
import re
import sqlite3


user_routes = Blueprint("user_routes", __name__)

VALID_ROLES = ["Employee", "Technician", "Admin"]


# =========================
# VALIDATE EMAIL
# =========================

def is_valid_email(email):

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return re.fullmatch(pattern, email) is not None


# =========================
# VALIDATE USER DATA
# =========================

def validate_user_data(data):

    if not isinstance(data, dict) or not data:
        return "A valid JSON request body is required"

    required_fields = [
        "name",
        "email",
        "department",
        "role"
    ]

    for field in required_fields:

        value = data.get(field)

        if not isinstance(value, str) or not value.strip():

            return f"{field.capitalize()} is required"

    name = data["name"].strip()
    email = data["email"].strip()
    department = data["department"].strip()
    role = data["role"].strip()

    if len(name) < 2:
        return "Name must contain at least 2 characters"

    if len(name) > 100:
        return "Name cannot exceed 100 characters"

    if len(email) > 254 or not is_valid_email(email):
        return "Invalid email format"

    if len(department) > 100:
        return "Department cannot exceed 100 characters"

    if role not in VALID_ROLES:
        return "Role must be Employee, Technician, or Admin"

    return None


# =========================
# USERS WEB PAGE
# =========================

@user_routes.route("/users-page", methods=["GET"])
def users_page():

    return render_template("users.html")


# =========================
# CREATE USER
# =========================

@user_routes.route("/users", methods=["POST"])
def create_user():

    data = request.get_json(silent=True)

    error = validate_user_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:

        user_id = User.create(
            data["name"].strip(),
            data["email"].strip(),
            data["department"].strip(),
            data["role"].strip()
        )

        return jsonify({
            "message": "User created successfully",
            "user_id": user_id
        }), 201

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Email already exists"
        }), 409


# =========================
# GET ALL USERS
# =========================

@user_routes.route("/users", methods=["GET"])
def get_users():

    users = User.get_all()

    return jsonify([
        dict(user) for user in users
    ]), 200


# =========================
# GET ONE USER
# =========================

@user_routes.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):

    user = User.get_by_id(user_id)

    if user is None:

        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify(dict(user)), 200


# =========================
# UPDATE USER
# =========================

@user_routes.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):

    data = request.get_json(silent=True)

    error = validate_user_data(data)

    if error:
        return jsonify({"error": error}), 400

    user = User.get_by_id(user_id)

    if user is None:

        return jsonify({
            "error": "User not found"
        }), 404

    try:

        User.update(
            user_id,
            data["name"].strip(),
            data["email"].strip(),
            data["department"].strip(),
            data["role"].strip()
        )

        return jsonify({
            "message": "User updated successfully"
        }), 200

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Email already exists"
        }), 409

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400
# =========================
# DELETE USER
# =========================

@user_routes.route(
    "/users/<int:user_id>",
    methods=["DELETE"]
)
def delete_user(user_id):

    user = User.get_by_id(user_id)

    if user is None:

        return jsonify({
            "error": "User not found"
        }), 404

    try:

        User.delete(user_id)

        return jsonify({
            "message": "User deleted successfully"
        }), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400