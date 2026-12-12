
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

    SESSION_REFRESH_EACH_REQUEST=False

)


# =========================
# REGISTER BLUEPRINTS
# =========================

app.register_blueprint(auth_routes)

app.register_blueprint(user_routes)

app.register_blueprint(asset_routes)

app.register_blueprint(ticket_routes)

app.register_blueprint(dashboard_routes)


# =========================
# TEMPLATE HELPERS
# =========================

app.jinja_env.globals["csrf_token"] = csrf_token


# =========================
# AUTHENTICATION GATE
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
        request.path == "/"
        or request.path == "/dashboard"
        or request.path.endswith("-page")
    )


    if g.current_user is None:

        if is_webpage:

            return redirect("/login")

        return jsonify({
            "error": "Authentication required"
        }), 401


    # Protect state-changing requests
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


    # Allow authenticated account information and logout
    if request.endpoint in (
        "auth_routes.logout",
        "auth_routes.current_user"
    ):

        return None


    # Temporary Admin-only access during Batch 1.
    # Technician and Employee permissions will be
    # implemented in the next batch.
    if g.current_user["role"] != "Admin":

        return jsonify({
            "error": "Access restricted to administrators"
        }), 403


    return None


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
            "error": "Database is temporarily busy. Please try again."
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

    return redirect("/dashboard")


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
