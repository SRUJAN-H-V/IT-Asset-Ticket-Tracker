
from flask import Blueprint, request, jsonify, render_template
from models.ticket import Ticket
from models.user import User
from models.asset import Asset
import sqlite3


ticket_routes = Blueprint("ticket_routes", __name__)


VALID_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Critical"
]

VALID_STATUSES = [
    "Open",
    "Assigned",
    "In Progress",
    "Resolved",
    "Closed"
]


# =========================
# VALIDATE TICKET DATA
# =========================

def validate_ticket_data(data):

    if not isinstance(data, dict) or not data:
        return "A valid JSON request body is required"

    title = data.get("title")
    description = data.get("description")

    if not isinstance(title, str) or not title.strip():

        return "Ticket title is required"

    if not isinstance(description, str) or not description.strip():

        return "Ticket description is required"

    if len(title.strip()) > 150:

        return "Ticket title cannot exceed 150 characters"

    if len(description.strip()) > 5000:

        return "Ticket description cannot exceed 5000 characters"

    priority = data.get("priority")

    if priority not in VALID_PRIORITIES:

        return "Invalid ticket priority"

    status = data.get("status")

    if status not in VALID_STATUSES:

        return "Invalid ticket status"

    # Validate reporting user

    user_id = data.get("user_id")

    if type(user_id) is not int or user_id <= 0:

        return "A valid user ID is required"

    if User.get_by_id(user_id) is None:

        return "Selected user does not exist"

    # Validate asset

    asset_id = data.get("asset_id")

    if asset_id is not None:

        if type(asset_id) is not int or asset_id <= 0:

            return "Asset ID must be a positive integer"

        if Asset.get_by_id(asset_id) is None:

            return "Selected asset does not exist"

    # Validate technician

    technician_id = data.get("technician_id")

    if technician_id is not None:

        if type(technician_id) is not int or technician_id <= 0:

            return "Technician ID must be a positive integer"

        technician = User.get_by_id(technician_id)

        if technician is None:

            return "Selected technician does not exist"

        if technician["role"] != "Technician":

            return "Selected user is not a technician"

    # Assigned or active tickets need a technician

    if (
        status in ["Assigned", "In Progress"]
        and technician_id is None
    ):

        return "A technician is required for this ticket status"

    return None


# =========================
# TICKETS WEB PAGE
# =========================

@ticket_routes.route("/tickets-page", methods=["GET"])
def tickets_page():

    return render_template("tickets.html")


# =========================
# CREATE TICKET
# =========================

@ticket_routes.route("/tickets", methods=["POST"])
def create_ticket():

    data = request.get_json(silent=True)

    if isinstance(data, dict):

        data.setdefault("priority", "Medium")

        if "status" not in data:

            data["status"] = (
                "Assigned"
                if data.get("technician_id") is not None
                else "Open"
            )

    error = validate_ticket_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:

        ticket_id = Ticket.create(
            data["title"].strip(),
            data["description"].strip(),
            data["priority"],
            data["status"],
            data["user_id"],
            data.get("asset_id"),
            data.get("technician_id")
        )

        return jsonify({
            "message": "Ticket created successfully",
            "ticket_id": ticket_id
        }), 201

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Invalid user, asset or technician relationship"
        }), 400


# =========================
# GET ALL TICKETS + FILTERS
# =========================

@ticket_routes.route("/tickets", methods=["GET"])
def get_tickets():

    status = request.args.get("status")
    priority = request.args.get("priority")
    user_id = request.args.get("user_id")

    if user_id:

        try:

            user_id = int(user_id)

            if user_id <= 0:

                return jsonify({
                    "error": "user_id must be a positive integer"
                }), 400

        except ValueError:

            return jsonify({
                "error": "user_id must be a number"
            }), 400

    if status and status not in VALID_STATUSES:

        return jsonify({
            "error": "Invalid ticket status"
        }), 400

    if priority and priority not in VALID_PRIORITIES:

        return jsonify({
            "error": "Invalid ticket priority"
        }), 400

    tickets = Ticket.get_all(
        status=status,
        priority=priority,
        user_id=user_id
    )

    return jsonify([
        dict(ticket) for ticket in tickets
    ]), 200


# =========================
# GET ONE TICKET
# =========================

@ticket_routes.route("/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):

    ticket = Ticket.get_by_id(ticket_id)

    if ticket is None:

        return jsonify({
            "error": "Ticket not found"
        }), 404

    return jsonify(dict(ticket)), 200


# =========================
# UPDATE TICKET
# =========================

@ticket_routes.route("/tickets/<int:ticket_id>", methods=["PUT"])
def update_ticket(ticket_id):

    ticket = Ticket.get_by_id(ticket_id)

    if ticket is None:

        return jsonify({
            "error": "Ticket not found"
        }), 404

    data = request.get_json(silent=True)

    error = validate_ticket_data(data)

    if error:
        return jsonify({"error": error}), 400

    try:

        Ticket.update(
            ticket_id,
            data["title"].strip(),
            data["description"].strip(),
            data["priority"],
            data["status"],
            data["user_id"],
            data.get("asset_id"),
            data.get("technician_id")
        )

        return jsonify({
            "message": "Ticket updated successfully"
        }), 200

    except sqlite3.IntegrityError:

        return jsonify({
            "error": "Invalid user, asset or technician relationship"
        }), 400


# =========================
# DELETE TICKET
# =========================

@ticket_routes.route("/tickets/<int:ticket_id>", methods=["DELETE"])
def delete_ticket(ticket_id):

    ticket = Ticket.get_by_id(ticket_id)

    if ticket is None:

        return jsonify({
            "error": "Ticket not found"
        }), 404

    Ticket.delete(ticket_id)

    return jsonify({
        "message": "Ticket deleted successfully"
    }), 200
