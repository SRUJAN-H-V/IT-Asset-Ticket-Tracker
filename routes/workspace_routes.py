
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    redirect,
    g
)

from models.workspace import Workspace


workspace_routes = Blueprint(
    "workspace_routes",
    __name__
)


VALID_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Critical"
]


# =========================
# PERSONAL WORKSPACE PAGE
# =========================

@workspace_routes.route("/workspace")
def workspace_page():

    if g.current_user["role"] == "Admin":

        return redirect("/dashboard")

    user_id = g.current_user["user_id"]
    role = g.current_user["role"]

    assets = Workspace.get_assets(user_id)

    tickets = Workspace.get_tickets(
        user_id,
        role
    )

    submitted_tickets = [
        ticket
        for ticket in tickets
        if ticket["user_id"] == user_id
    ]

    assigned_tickets = [
        ticket
        for ticket in tickets
        if (
            role == "Technician"
            and ticket["technician_id"] == user_id
        )
    ]

    statistics = {

        "assets": len(assets),

        "submitted": len(submitted_tickets),

        "active": sum(
            ticket["status"] in (
                "Open",
                "Assigned",
                "In Progress"
            )
            for ticket in submitted_tickets
        ),

        "resolved": sum(
            ticket["status"] in (
                "Resolved",
                "Closed"
            )
            for ticket in submitted_tickets
        ),

        "assigned": len(assigned_tickets),

        "pending_work": sum(
            ticket["status"] in (
                "Assigned",
                "In Progress"
            )
            for ticket in assigned_tickets
        )

    }

    return render_template(
        "workspace.html",
        assets=assets,
        submitted_tickets=submitted_tickets,
        assigned_tickets=assigned_tickets,
        statistics=statistics
    )


# =========================
# GET PERSONAL ASSETS
# =========================

@workspace_routes.route(
    "/api/workspace/assets",
    methods=["GET"]
)
def personal_assets():

    assets = Workspace.get_assets(
        g.current_user["user_id"]
    )

    return jsonify([
        dict(asset) for asset in assets
    ]), 200


# =========================
# GET PERSONAL TICKETS
# =========================

@workspace_routes.route(
    "/api/workspace/tickets",
    methods=["GET"]
)
def personal_tickets():

    tickets = Workspace.get_tickets(
        g.current_user["user_id"],
        g.current_user["role"]
    )

    return jsonify([
        dict(ticket) for ticket in tickets
    ]), 200


# =========================
# CREATE PERSONAL TICKET
# =========================

@workspace_routes.route(
    "/api/workspace/tickets",
    methods=["POST"]
)
def create_personal_ticket():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid JSON request"
        }), 400


    allowed_fields = {
        "title",
        "description",
        "priority",
        "asset_id"
    }

    if set(data) - allowed_fields:

        return jsonify({
            "error": "Unsupported ticket fields"
        }), 400


    title = data.get("title")

    description = data.get("description")

    priority = data.get(
        "priority",
        "Medium"
    )

    asset_id = data.get("asset_id")


    if (
        not isinstance(title, str)
        or not title.strip()
        or len(title.strip()) > 150
    ):

        return jsonify({
            "error": "Enter a valid ticket title"
        }), 400


    if (
        not isinstance(description, str)
        or not description.strip()
        or len(description.strip()) > 5000
    ):

        return jsonify({
            "error": "Enter a valid ticket description"
        }), 400


    if priority not in VALID_PRIORITIES:

        return jsonify({
            "error": "Invalid priority"
        }), 400


    if asset_id is not None:

        if type(asset_id) is not int or asset_id <= 0:

            return jsonify({
                "error": "Invalid asset ID"
            }), 400


    try:

        ticket_id = Workspace.create_ticket(
            g.current_user["user_id"],
            title.strip(),
            description.strip(),
            priority,
            asset_id
        )

        return jsonify({
            "message": "Ticket submitted successfully",
            "ticket_id": ticket_id
        }), 201

    except PermissionError as error:

        return jsonify({
            "error": str(error)
        }), 403


# =========================
# TECHNICIAN UPDATE
# =========================

@workspace_routes.route(
    "/api/workspace/tickets/<int:ticket_id>/status",
    methods=["PATCH"]
)
def update_personal_ticket(ticket_id):

    if g.current_user["role"] != "Technician":

        return jsonify({
            "error": "Technician access required"
        }), 403


    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid JSON request"
        }), 400


    if set(data) != {"status"}:

        return jsonify({
            "error": "Only status updates are permitted"
        }), 400


    new_status = data.get("status")

    if new_status not in (
        "In Progress",
        "Resolved"
    ):

        return jsonify({
            "error": "Invalid status"
        }), 400


    try:

        Workspace.update_ticket_status(
            ticket_id,
            g.current_user["user_id"],
            new_status
        )

        return jsonify({
            "message": "Ticket status updated"
        }), 200

    except PermissionError as error:

        return jsonify({
            "error": str(error)
        }), 403

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400
