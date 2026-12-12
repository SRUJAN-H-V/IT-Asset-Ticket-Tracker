
import os
import secrets
import sqlite3

from datetime import timedelta

from flask import (
    Flask,
    jsonify,
    redirect,
    request,
    g
)

from database.database import initialize_database

from routes.user_routes import user_routes
from routes.asset_routes import asset_routes
from routes.ticket_routes import ticket_routes
from routes.dashboard_routes import dashboard_routes
from routes.workspace_routes import workspace_routes

from routes.auth_routes import (
    auth_routes,
    load_current_user,
    csrf_token,
    valid_csrf
)


app = Flask(__name__)


# =========================
# SESSION CONFIGURATION
# =========================

app.config.update(

    SECRET_KEY=(
        os.getenv("SECRET_KEY")
        or secrets.token_hex(32)
    ),

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SAMESITE="Lax",

    SESSION_COOKIE_SECURE=(
        os.getenv("COOKIE_SECURE", "0") == "1"
    ),

    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),

    SESSION_REFRESH_EACH_REQUEST=False,

    MAX_CONTENT_LENGTH=1024 * 1024

)


# =========================
# REGISTER BLUEPRINTS
# =========================

app.register_blueprint(auth_routes)
app.register_blueprint(user_routes)
app.register_blueprint(asset_routes)
app.register_blueprint(ticket_routes)
app.register_blueprint(dashboard_routes)
app.register_blueprint(workspace_routes)


# =========================
# TEMPLATE HELPERS
# =========================

app.jinja_env.globals["csrf_token"] = csrf_token


# =========================
# AUTHENTICATION AND RBAC
# =========================

@app.before_request
def protect_application():

    if request.endpoint == "static":

        return None


    load_current_user()


    if request.endpoint == "auth_routes.login":

        return None


    if request.endpoint is None:

        return None


    is_webpage = (
        request.path in (
            "/",
            "/dashboard",
            "/workspace"
        )
        or request.path.endswith("-page")
    )


    # Authentication
    if g.current_user is None:

        if (
            is_webpage
            or request.endpoint == "auth_routes.logout"
        ):

            return redirect("/login")

        return jsonify({
            "error": "Authentication required"
        }), 401


    # CSRF protection
    if request.method in (
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    ):

        if not valid_csrf():

            return jsonify({
                "error": "Invalid CSRF token"
            }), 400


    # Shared authenticated endpoints
    if request.endpoint in (
        "auth_routes.logout",
        "auth_routes.current_user",
        "home"
    ):

        return None


    role = g.current_user["role"]


    # =========================
    # ADMIN PERMISSIONS
    # =========================

    if role == "Admin":

        # Personal workspace APIs are intended
        # for Employee and Technician accounts.
        if (
            request.blueprint == "workspace_routes"
            and request.endpoint !=
                "workspace_routes.workspace_page"
        ):

            return jsonify({
                "error": "Use administrator APIs"
            }), 403


        # Prevent accidental self-deletion or
        # removal of one's own administrator role.
        if request.endpoint in (
            "user_routes.delete_user",
            "user_routes.update_user"
        ):

            target_id = (
                request.view_args or {}
            ).get("user_id")

            if target_id == g.current_user["user_id"]:

                if request.method == "DELETE":

                    return jsonify({
                        "error": (
                            "You cannot delete "
                            "your own administrator account"
                        )
                    }), 403

                if request.method == "PUT":

                    data = request.get_json(
                        silent=True
                    )

                    if (
                        isinstance(data, dict)
                        and "role" in data
                        and data["role"] != "Admin"
                    ):

                        return jsonify({
                            "error": (
                                "You cannot remove your "
                                "own administrator role"
                            )
                        }), 403

        return None


    # =========================
    # EMPLOYEE AND TECHNICIAN
    # =========================

    if role in ("Employee", "Technician"):

        if request.blueprint == "workspace_routes":

            return None


        # Redirect restricted webpages
        # to the personal workspace.
        if is_webpage and request.method == "GET":

            return redirect("/workspace")


        # Reject all administrator API requests.
        return jsonify({
            "error": "You do not have permission"
        }), 403


    return jsonify({
        "error": "Access denied"
    }), 403


# =========================
# SECURITY RESPONSE HEADERS
# =========================

@app.after_request
def security_headers(response):

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = (
        "same-origin"
    )

    if request.endpoint != "static":

        response.headers["Cache-Control"] = (
            "no-store"
        )

    return response


# =========================
# DATABASE ERROR HANDLING
# =========================

@app.errorhandler(sqlite3.OperationalError)
def handle_database_operational_error(error):

    app.logger.error(
        "Database operational error: %s",
        error
    )

    if "locked" in str(error).lower():

        return jsonify({
            "error": (
                "Database is temporarily busy. "
                "Please try again."
            )
        }), 503

    return jsonify({
        "error": "A database operation failed"
    }), 500


@app.errorhandler(sqlite3.DatabaseError)
def handle_database_error(error):

    app.logger.error(
        "Database error: %s",
        error
    )

    return jsonify({
        "error": "An unexpected database error occurred"
    }), 500


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    if g.current_user["role"] == "Admin":

        return redirect("/dashboard")

    return redirect("/workspace")


# =========================
# START APPLICATION
# =========================

if __name__ == "__main__":

    initialize_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=os.getenv("FLASK_DEBUG", "0") == "1"
    )
